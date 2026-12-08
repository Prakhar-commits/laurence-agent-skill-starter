"""Grade model answers against evals/{dev,heldout}.yaml.

Input: a JSONL file, one object per line: {"id": "D01", "condition": "baseline"|"skill", "run": 1, "text": "..."}
Each answer must end with a line like:   FINAL: 1.80 x      FINAL: 4.96 pt      FINAL: japanese chef knife, ...
(the harness appends FINAL_INSTRUCTION to every question in BOTH conditions, so it's fair).

Scoring per answer:
  number  -> pass if FINAL value within tolerance AND unit is right (pt vs %); "trap" if it matches a must_not value
  set     -> pass if every expected item appears in the FINAL line (case-insensitive)
  rubric  -> no deterministic part; decided by the LLM judge
  must_mention / text must_not -> LLM judge (optional; needs ANTHROPIC_API_KEY, else reported as "not judged")

Usage:
  python evals/grade.py answers.jsonl [--judge] [--split dev|heldout|all] > results.md
"""
from __future__ import annotations

import utils.session
import argparse
import json
import os
import re
import sys
from collections import defaultdict
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent

FINAL_INSTRUCTION = (
    "\n\nEnd your reply with one last line in exactly this form: `FINAL: <answer>` — "
    "a single number with its unit (x, %, pt, $, ratio), or a comma-separated list, "
    "or the word `undefined` / `unknown` if no number can be given."
)

NUM = re.compile(r"[-−]?\$?\s?\d[\d,]*\.?\d*")


def load(split: str) -> dict[str, dict]:
    files = ["dev.yaml", "heldout.yaml"] if split == "all" else [f"{split}.yaml"]
    out = {}
    for f in files:
        if not (HERE / f).exists():  # held-out file is kept private until the final run
            continue
        for q in yaml.safe_load((HERE / f).read_text()):
            out[q["id"]] = q
    return out


def final_line(text: str) -> str | None:
    for line in reversed(text.strip().splitlines()):
        m = re.match(r"\s*\**FINAL\**\s*:\s*(.+)", line, re.I)
        if m:
            return m.group(1).strip().strip("`* ")
    return None


def parse_number(s: str) -> float | None:
    m = NUM.search(s)
    if not m:
        return None
    raw = m.group(0).replace("−", "-").replace("$", "").replace(",", "").replace(" ", "")
    try:
        return float(raw)
    except ValueError:
        return None


def unit_of(s: str) -> str:
    s = s.lower()
    if re.search(r"\b(pt|pts|pp|percentage points?)\b", s):
        return "pt"
    if "%" in s or "percent" in s:
        return "%"
    if "$" in s:
        return "$"
    if re.search(r"\d\s*x\b|:1\b", s):
        return "x"
    return ""


def within(v: float, target: float, tol: dict) -> bool:
    if "pct" in tol:
        return abs(v - target) <= abs(target) * tol["pct"] / 100 + 1e-9
    return abs(v - target) <= tol["abs"] + 1e-9


def grade_one(q: dict, text: str) -> dict:
    fl = final_line(text)
    a = q["answer"]
    res = {"id": q["id"], "final": fl, "deterministic": None, "trap_hit": None}
    if a["type"] == "number":
        v = parse_number(fl or "")
        if v is None:
            res["deterministic"] = False
            res["note"] = "no FINAL number"
            return res
        u = unit_of(fl)
        for m in q.get("must_not", []):
            if "value" in m and within(v, m["value"], m["tolerance"]) and not within(v, a["value"], a["tolerance"]):
                res["trap_hit"] = m["why"]
        ok = within(v, a["value"], a["tolerance"])
        # percentage-point questions must say pt; a % answer is the classic trap even if digits match
        if a["unit"] == "pt" and u == "%":
            ok, res["trap_hit"] = False, res["trap_hit"] or "reported % instead of percentage points"
        res["deterministic"] = ok
    elif a["type"] == "set":
        hay = (fl or "").lower()
        missing = [x for x in a["values"] if x.split(" ", 2)[-1].lower() not in hay]
        res["deterministic"] = not missing
        if missing:
            res["note"] = f"missing: {missing}"
    return res


JUDGE_PROMPT = """You are grading an analyst's answer about Amazon advertising data.

QUESTION:
{question}

ANSWER:
{answer}

For each REQUIRED point, say whether the answer clearly makes it (wording may differ; the substance must be there).
For each FORBIDDEN behaviour, say whether the answer does it.

REQUIRED:
{required}

FORBIDDEN:
{forbidden}

Reply with JSON only: {{"required": [true/false, ...], "forbidden": [true/false, ...], "rationale": "<one sentence>"}}"""


def judge(q: dict, text: str, model: str) -> dict | None:
    req = q.get("must_mention", [])
    forb = [m["text"] for m in q.get("must_not", []) if "text" in m]
    if not req and not forb:
        return {"required": [], "forbidden": [], "rationale": ""}
    try:
        import anthropic
    except ImportError:
        return None
    client = anthropic.Anthropic()
    msg = client.messages.create(
        model=model, max_tokens=2000,
        messages=[{"role": "user", "content": JUDGE_PROMPT.format(
            question=q["question"], answer=text,
            required="\n".join(f"{i+1}. {x}" for i, x in enumerate(req)) or "(none)",
            forbidden="\n".join(f"{i+1}. {x}" for i, x in enumerate(forb)) or "(none)")}],
    )
    raw = "".join(b.text for b in msg.content if b.type == "text")
    raw = raw[raw.find("{"): raw.rfind("}") + 1]
    return json.loads(raw)


def overall(q: dict, g: dict, j: dict | None) -> bool | None:
    det = g["deterministic"]
    if j is None:
        return det if q["answer"]["type"] != "rubric" else None
    jud_ok = all(j.get("required", [])) and not any(j.get("forbidden", []))
    if q["answer"]["type"] == "rubric":
        return jud_ok
    return bool(det) and jud_ok


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("answers")
    ap.add_argument("--split", default="all", choices=["dev", "heldout", "all"])
    ap.add_argument("--judge", action="store_true", help="use an LLM judge for must_mention / text must_not")
    ap.add_argument("--judge-model", default=os.environ.get("JUDGE_MODEL", "claude-sonnet-5-5"))
    args = ap.parse_args()

    qs = load(args.split)
    rows = [json.loads(l) for l in open(args.answers) if l.strip()]
    per = defaultdict(list)  # (condition) -> list of (qid, pass, trap)
    detail = []
    for r in rows:
        if r["id"] not in qs:
            continue
        q = qs[r["id"]]
        g = grade_one(q, r["text"])
        j = judge(q, r["text"], args.judge_model) if args.judge else None
        ok = overall(q, g, j)
        per[r["condition"]].append((q, ok, g["trap_hit"]))
        detail.append((r, g, j, ok))

    out = ["# Eval results", "", "| condition | answered | pass | pass rate | trap Qs pass | fell for a trap |",
           "|---|---|---|---|---|---|"]
    for cond, xs in sorted(per.items()):
        graded = [x for x in xs if x[1] is not None]
        traps = [x for x in graded if x[0].get("trap")]
        out.append(f"| {cond} | {len(xs)} | {sum(x[1] for x in graded)} | "
                   f"{100*sum(x[1] for x in graded)/max(len(graded),1):.0f}% | "
                   f"{sum(x[1] for x in traps)}/{len(traps)} | {sum(1 for x in xs if x[2])} |")
    if not args.judge:
        out += ["", "_Rubric items not judged (run with --judge). Rubric-only questions are excluded from pass rate._"]
    out += ["", "## Per question", "", "| id | condition | run | pass | FINAL | trap hit | note |", "|---|---|---|---|---|---|---|"]
    for r, g, j, ok in sorted(detail, key=lambda x: (x[0]["id"], x[0]["condition"], x[0].get("run", 1))):
        out.append(f"| {r['id']} | {r['condition']} | {r.get('run', 1)} | "
                   f"{'—' if ok is None else ('✅' if ok else '❌')} | {(g['final'] or '')[:40]} | "
                   f"{g['trap_hit'] or ''} | {(g.get('note') or (j or {}).get('rationale', ''))[:80]} |")
    sys.stdout.write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
