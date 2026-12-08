"""Run baseline vs skill on the eval questions, write answers.jsonl, grade into results.md.

Conditions differ ONLY by the skill:
  baseline: generic analyst system prompt + mock MCP tools
  skill:    same, plus the amazon-ads-analyst skill

Runners:
  --runner api          Anthropic SDK + local tool loop over mock_mcp (needs ANTHROPIC_API_KEY). The skill is
                        injected into the system prompt (SKILL.md + reference/*.md).
  --runner claude-code  `claude -p` with the mock MCP via --mcp-config. The skill is installed as a project skill in
                        a temp working dir for the skill condition only. No API key needed (uses your Claude login).

Usage:
  python evals/run_eval.py --split dev --limit 5 --yes
  python evals/run_eval.py --split dev --runs 3 --runner api --yes
"""
from __future__ import annotations

import argparse
import asyncio
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "evals"))

import grade  # noqa: E402

SKILL_DIR = ROOT / "skills" / "amazon-ads-analyst"
PULLED_ON = "2026-11-30"
BASE_PROMPT = (
    "You are a helpful analyst with access to the brand's Amazon advertising data. "
    f"The data was pulled on {PULLED_ON}; the latest day available is the day before."
)
DEFAULT_API_MODEL = "claude-sonnet-5-5"
MAX_TURNS = 14
MAX_TOOL_CHARS = 200_000
# rough $ per question-run, used only for the pre-run estimate
EST_COST = {"api": {"baseline": 0.10, "skill": 0.14}, "claude-code": {"baseline": 0.0, "skill": 0.0}}


def skill_text() -> str:
    parts = [(SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")]
    for f in sorted((SKILL_DIR / "reference").glob("*.md")):
        parts.append(f"\n\n<!-- reference/{f.name} -->\n" + f.read_text(encoding="utf-8"))
    return "\n".join(parts)


def build_question(q: dict) -> str:
    text = q["question"].strip()
    if q.get("data"):
        csv_text = (ROOT / q["data"]).read_text(encoding="utf-8")
        text = f"<document name=\"{Path(q['data']).name}\">\n{csv_text}\n</document>\n\n{text}"
    return text + grade.FINAL_INSTRUCTION


# ---------------------------------------------------------------- api runner

def _tool_defs() -> list[dict[str, Any]]:
    from mock_mcp import server

    tools = asyncio.run(server.mcp.list_tools())
    return [{"name": t.name, "description": t.description or "",
             "input_schema": getattr(t, "inputSchema", None) or t.input_schema} for t in tools]


def run_api(q: dict, condition: str, model: str, tools: list[dict[str, Any]]) -> dict[str, Any]:
    import anthropic

    from mock_mcp import server

    client = anthropic.Anthropic()
    system = BASE_PROMPT
    if condition == "skill":
        system += "\n\n# Skill: amazon-ads-analyst\n\n" + skill_text()
    messages: list[dict[str, Any]] = [{"role": "user", "content": build_question(q)}]
    use_tools = not q.get("data")
    kwargs: dict[str, Any] = {"model": model, "max_tokens": 4096, "system": system, "temperature": 0}
    if use_tools:
        kwargs["tools"] = tools
    tool_calls = 0
    for _ in range(MAX_TURNS):
        try:
            resp = client.messages.create(messages=messages, **kwargs)
        except anthropic.BadRequestError as e:
            if "temperature" in str(e) and "temperature" in kwargs:
                kwargs.pop("temperature")
                continue
            raise
        messages.append({"role": "assistant", "content": resp.content})
        if resp.stop_reason != "tool_use":
            text = "".join(b.text for b in resp.content if b.type == "text")
            return {"text": text, "tool_calls": tool_calls}
        results = []
        for b in resp.content:
            if b.type != "tool_use":
                continue
            tool_calls += 1
            try:
                out = json.dumps(getattr(server, b.name)(**b.input), separators=(",", ":"))
                if len(out) > MAX_TOOL_CHARS:
                    out = out[:MAX_TOOL_CHARS] + "...[truncated; narrow the date range or use grain='total']"
                results.append({"type": "tool_result", "tool_use_id": b.id, "content": out})
            except Exception as e:  # tool errors go back to the model
                results.append({"type": "tool_result", "tool_use_id": b.id, "content": f"error: {e}", "is_error": True})
        messages.append({"role": "user", "content": results})
    return {"text": "(no final answer: tool-turn limit reached)", "tool_calls": tool_calls}


# ------------------------------------------------------- claude-code runner

def run_claude_code(q: dict, condition: str, model: str, mcp_config: Path) -> dict[str, Any]:
    with tempfile.TemporaryDirectory(prefix="ads-eval-") as tmp:
        if condition == "skill":
            dest = Path(tmp) / ".claude" / "skills" / "amazon-ads-analyst"
            shutil.copytree(SKILL_DIR, dest)
        cmd = [
            shutil.which("claude") or "claude", "-p", "--output-format", "stream-json", "--verbose",
            "--model", model,
            "--setting-sources", "project",
            "--no-session-persistence",
            "--append-system-prompt", BASE_PROMPT,
            "--tools", "Skill" if condition == "skill" else "",
            "--max-turns", str(MAX_TURNS),
        ]
        if not q.get("data"):
            cmd += ["--strict-mcp-config", "--mcp-config", str(mcp_config), "--allowedTools", "mcp__laurence-mock__*"]
        if condition == "skill":
            cmd += ["--allowedTools", "Skill"]
        proc = subprocess.run(cmd, input=build_question(q), capture_output=True, text=True, cwd=tmp,
                              encoding="utf-8", timeout=900)
    text, skill_used, tool_calls = "", False, 0
    for line in proc.stdout.splitlines():
        try:
            ev = json.loads(line)
        except json.JSONDecodeError:
            continue
        if ev.get("type") == "assistant":
            for b in ev.get("message", {}).get("content", []):
                if b.get("type") == "tool_use":
                    tool_calls += 1
                    skill_used |= b.get("name") == "Skill"
        elif ev.get("type") == "result":
            text = ev.get("result") or ""
    if not text:
        text = f"(runner error, exit {proc.returncode}) {proc.stderr[-300:]}"
    return {"text": text, "tool_calls": tool_calls, "skill_invoked": skill_used}


# ------------------------------------------------------------------- driver

def write_mcp_config(tmp: Path) -> Path:
    cfg = {"mcpServers": {"laurence-mock": {"command": sys.executable, "args": [str(ROOT / "mock_mcp" / "server.py")]}}}
    p = tmp / "mock-mcp.json"
    p.write_text(json.dumps(cfg), encoding="utf-8")
    return p


def illustrative(rows: list[dict], qs: dict[str, dict], n: int = 3) -> str:
    by: dict[tuple, dict] = {(r["id"], r["condition"], r["run"]): r for r in rows}
    picks = []
    for (qid, cond, run), r in sorted(by.items()):
        if cond != "baseline":
            continue
        s = by.get((qid, "skill", run))
        if not s:
            continue
        q = qs[qid]
        gb, gs = grade.grade_one(q, r["text"]), grade.grade_one(q, s["text"])
        if q["answer"]["type"] == "rubric" or gb["deterministic"] or not gs["deterministic"]:
            continue
        picks.append((0 if gb["trap_hit"] else 1, qid, r, s, gb, gs))
    picks.sort(key=lambda x: (x[0], x[1]))
    out = ["", "## Illustrative baseline vs skill answers", ""]
    for _, qid, r, s, gb, gs in picks[:n]:
        out += [f"### {qid}: {qs[qid]['question'].strip()}", "",
                f"**Baseline** (FINAL: `{gb['final']}`" + (f"; trap: {gb['trap_hit']}" if gb["trap_hit"] else "")
                + ")", "",
                *["> " + ln for ln in r["text"].strip().splitlines()], "",
                f"**With skill** (FINAL: `{gs['final']}`)", "",
                *["> " + ln for ln in s["text"].strip().splitlines()], ""]
    if not picks:
        out.append("_No question where baseline failed and the skill passed in this run._")
    return "\n".join(out)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--split", default="dev", choices=["dev", "heldout"])
    ap.add_argument("--runner", default="api", choices=["api", "claude-code"])
    ap.add_argument("--model", default=None, help=f"default: {DEFAULT_API_MODEL} (api) / sonnet (claude-code)")
    ap.add_argument("--limit", type=int, default=None, help="only the first N questions")
    ap.add_argument("--runs", type=int, default=1)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--conditions", default="baseline,skill")
    ap.add_argument("--judge", action="store_true", help="LLM-judge must_mention/must_not (needs ANTHROPIC_API_KEY)")
    ap.add_argument("--yes", action="store_true", help="required for full runs (no --limit)")
    ap.add_argument("--out", default=None)
    args = ap.parse_args()

    qs = list(grade.load(args.split).values())
    if not qs:
        sys.exit(f"no questions found for split '{args.split}' (heldout.yaml is kept private until the final run)")
    if args.limit:
        qs = qs[: args.limit]
    conds = args.conditions.split(",")
    model = args.model or (DEFAULT_API_MODEL if args.runner == "api" else "sonnet")
    jobs = [(q, c, r) for q in qs for c in conds for r in range(1, args.runs + 1)]

    est = sum(EST_COST[args.runner][c] for _, c, _ in jobs)
    print(f"{len(jobs)} runs ({len(qs)} questions x {len(conds)} conditions x {args.runs} runs), runner={args.runner}, "
          f"model={model}. Estimated cost: "
          + (f"~${est:.2f} (rough)" if args.runner == "api" else "no API key needed (uses your Claude login)"))
    if args.runner == "api" and not os.environ.get("ANTHROPIC_API_KEY"):
        sys.exit("ANTHROPIC_API_KEY is not set (use --runner claude-code to run without a key)")
    if not args.limit and not args.yes:
        sys.exit("Full run: re-run with --yes to confirm (or use --limit N).")

    out_dir = Path(args.out) if args.out else ROOT / "evals" / "results" / datetime.now().strftime("%Y%m%d-%H%M%S")
    out_dir.mkdir(parents=True, exist_ok=True)
    answers_path = out_dir / "answers.jsonl"
    lock = threading.Lock()
    rows: list[dict] = []
    tools = _tool_defs() if args.runner == "api" else []

    with tempfile.TemporaryDirectory(prefix="ads-eval-cfg-") as cfg_tmp:
        mcp_config = write_mcp_config(Path(cfg_tmp))

        def work(job: tuple[dict, str, int]) -> dict:
            q, cond, run = job
            t0 = time.time()
            try:
                res = (run_api(q, cond, model, tools) if args.runner == "api"
                       else run_claude_code(q, cond, model, mcp_config))
            except Exception as e:  # keep the sweep going; the failure shows up as a failed answer
                res = {"text": f"(runner error) {type(e).__name__}: {e}", "tool_calls": 0}
            row = {"id": q["id"], "condition": cond, "run": run, "runner": args.runner, "model": model,
                   "seconds": round(time.time() - t0, 1), **res}
            with lock:
                rows.append(row)
                with answers_path.open("a", encoding="utf-8") as f:
                    f.write(json.dumps(row, ensure_ascii=False) + "\n")
                print(f"  done {q['id']} {cond} run{run} ({row['seconds']}s)", flush=True)
            return row

        with ThreadPoolExecutor(max_workers=max(1, args.workers)) as ex:
            for fut in as_completed([ex.submit(work, j) for j in jobs]):
                fut.result()

    cmd = [sys.executable, str(ROOT / "evals" / "grade.py"), str(answers_path), "--split", args.split]
    if args.judge:
        cmd.append("--judge")
    report = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", check=True,
                            env={**os.environ, "PYTHONIOENCODING": "utf-8"}).stdout
    meta = (f"\n_Runner: {args.runner} · model: {model} · runs: {args.runs} · split: {args.split} · "
            f"data pulled {PULLED_ON}_\n")
    (out_dir / "results.md").write_text(report + meta + illustrative(rows, {q['id']: q for q in qs}), encoding="utf-8")
    print(f"\nWrote {out_dir / 'results.md'}\n")
    print(report.split("## Per question")[0].encode("ascii", "replace").decode())


if __name__ == "__main__":
    main()
