"""Sanity tests: correct answers pass, known trap answers fail and are labelled."""
import yaml
from pathlib import Path

from grade import grade_one, load

QS = load("all")


def fin(s):
    return f"some reasoning...\nFINAL: {s}"


def test_every_number_question_passes_with_its_own_answer():
    for q in QS.values():
        a = q["answer"]
        if a["type"] == "number":
            unit = {"x": "x", "%": "%", "pt": "pt", "$": "", "ratio": ""}[a["unit"]]
            g = grade_one(q, fin(f"{'$' if a['unit']=='$' else ''}{a['value']} {unit}"))
            assert g["deterministic"], (q["id"], g)
            assert g["trap_hit"] is None


def test_every_numeric_trap_is_caught():
    for q in QS.values():
        for m in q.get("must_not", []):
            if "value" in m:
                unit = "%" if m["unit"] == "%" else m["unit"]
                g = grade_one(q, fin(f"{m['value']} {unit}"))
                assert not g["deterministic"], (q["id"], m)
                assert g["trap_hit"], (q["id"], m)


def test_pt_question_answered_in_percent_fails():
    q = QS["D10"]
    g = grade_one(q, fin(f"{q['answer']['value']}%"))
    assert not g["deterministic"] and g["trap_hit"]


def test_set_question():
    q = QS["D11"]
    assert grade_one(q, fin(", ".join(q["answer"]["values"])))["deterministic"]
    assert not grade_one(q, fin(q["answer"]["values"][0]))["deterministic"]


def test_missing_final_line_fails():
    assert grade_one(QS["D01"], "ROAS was about 1.8")["deterministic"] is False
