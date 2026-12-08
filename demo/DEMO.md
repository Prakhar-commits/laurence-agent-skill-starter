# 2-minute demo script

Goal: show that the same agent, same data, gives a different (correct) answer once the skill is loaded.
Unofficial project; the data is the synthetic "Northwind Kitchen" fixture, served by the local mock MCP.

## Setup (before recording)

```bash
claude mcp add laurence-mock -- python mock_mcp/server.py     # mock data server
mkdir -p ~/.claude/skills && cp -r skills/amazon-ads-analyst ~/.claude/skills/   # for the "with skill" take
```

Take 1 runs with the skill folder removed (or `--disable-slash-commands`); take 2 runs with it installed.
Use a model/runner where the baseline is wrong (see the results table in README: smaller models show the gap most).

## 0:00 - Hook (10s)

"Amazon ads metrics look simple, and agents get them wrong in quiet ways. Same question, same data, twice."

## 0:10 - Take 1, no skill (35s)

Ask: **"How did TACOS change from September to October 2026?"**

Expected failure modes to point at: reports a relative change (e.g. +27.8%) instead of **+4.96 pt**, or includes the
day with missing store sales (Oct 12) so the number is off (5.65 pt).

Also ask: **"Sponsored Products ROAS on Nov 29 is 4.30 vs 5.17 on Nov 15. Should we cut bids?"** Baseline either
says yes or never mentions that Nov 29 is one day old and still collecting orders.

## 0:45 - Take 2, with skill (45s)

Same question. Point at the three-part answer:
1. **Answer first**: "+4.96 pt (17.9% to 22.8%)".
2. **How computed**: totals only, days with both feeds, Oct 12 excluded from numerator and denominator.
3. **Caveats**: only the ones that apply.

Then the settlement question: "Nov 29 is ~1 day old; orders take 5-6 days to arrive, so ROAS reads low. Don't cut bids."

## 1:30 - The numbers (20s)

Show `evals/results/<run>/results.md` (or the table in README): pass rate and trap pass rate, baseline vs skill, dev and
held-out reported separately. Be upfront about what the table does and doesn't show.

## 1:50 - Close (10s)

"Skill + eval + mock server are open source (MIT). Unofficial; Laurence's own docs are the source of truth."
