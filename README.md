# amazon-ads-analyst

> **Unofficial community project. Not affiliated with or endorsed by Laurence.** Laurence's own
> [docs](https://www.laurence.com/docs/llms.txt) are the source of truth for every definition here.

**An AI assistant add-on that stops it getting your Amazon ad numbers wrong.**

AI assistants are good at reading an ads report and bad at the quiet traps in it. This skill gives them the rules so
they answer like an experienced Amazon ads analyst, and show their working.

## What it does

Load it, then ask normal questions about your Amazon ads. It makes the assistant:

- **Calculate ROAS, ACOS, CPC and TACOS from totals**, not by averaging daily or per-row figures (the most common error).
- **Report changes in percentage points**: TACOS 10% to 12% is +2.0 pt, not "+20%".
- **Warn about days that haven't settled.** Amazon keeps adding orders for about 6 days, so yesterday always looks worse than it will. It won't tell you to cut bids because of that.
- **Judge by profit, not ACOS targets.** It works out breakeven ROAS (1 / margin), your max cost per click, and max cost to win a customer, and it states the assumptions it makes.
- **Treat spend with no sales as "ACOS undefined"**, rank the wasteful search terms, and suggest a click threshold before you negate.
- **Catch reporting quirks**: Sponsored Brands uses a 14-day window (no 7-day), restated spend can be negative, missing data is not zero, "SP-API" is not Sponsored Products.
- **Answer in one shape**: the number first, then "How computed", then "Caveats".

Example: ask "TACOS went from 17.9% to 22.8%, how much is that?" and the answer is "+5.0 pt", with the working and the
caveat about days where sales data was missing.

## Use it in 3 steps

**1. Get your data.** Either export reports from the Amazon Ads console (Search term report, Campaign report, and a
Seller Central Business Report or Sales Dashboard for total sales), or, if you're a Laurence customer, connect their MCP
(below). Both the older and the newer console export formats work, in any currency.

**2. Add the skill** (pick the one that matches your tool):

| Your tool | What to do |
|---|---|
| **Claude (claude.ai or Desktop app)** | Settings > Skills (under Capabilities) > upload [`dist/amazon-ads-analyst.zip`](dist/amazon-ads-analyst.zip). |
| **Claude Code** | `/plugin marketplace add Prakhar-commits/laurence-agent-skill-starter` then `/plugin install amazon-ads-analyst --marketplace Prakhar-commits/laurence-agent-skill-starter`. Or copy `skills/amazon-ads-analyst` into `~/.claude/skills/`. |
| **ChatGPT, Cursor, Gemini, Codex, any other AI** | Open [`dist/amazon-ads-analyst-paste.md`](dist/amazon-ads-analyst-paste.md), copy everything, and paste it into the tool's custom instructions / rules / project instructions (or at the start of the chat). |

**3. Ask.** Attach your CSV exports to the chat and ask, for example:

- "What's my overall ROAS and ACOS? Which search terms are wasting money?"
- "Should I cut bids? Sales look weak the last few days."
- "My margin is 30%. What's the most I can pay per click on this keyword?"
- "Compare these two ad groups. Which made more profit?" (tell it each group's margin)
- "What's my TACOS?" (attach the sales dashboard too)

It will ask for your margin (price, Amazon fees, cost of goods) when a profit verdict needs it. It doesn't need API keys.

### Optional: live data with Laurence (customers only)

Laurence has a read-only MCP server that lets your assistant fetch account data itself, and a public docs server.

```bash
claude mcp add --transport http laurence-docs https://www.laurence.com/docs/mcp     # public, anyone
claude mcp add --transport http laurence https://mcp.laurence.com/mcp                # needs a Laurence login, then run /mcp
# token instead of OAuth: add  --header "Authorization: Bearer lmcp_..."
```
In claude.ai: Settings > Connectors > Add custom connector > paste `https://mcp.laurence.com/mcp`. Other tools: see
Laurence's [Connect with MCP](https://www.laurence.com/docs/laurence-for-agents/mcp.md) page. The plugin installs both
servers for you.

> The live Laurence MCP is **untested** here (no customer login). The skill discovers tool names at runtime and never
> hard-codes them.

### Troubleshooting
- **The assistant doesn't seem to use it:** mention it ("use the amazon-ads-analyst skill") or use the paste version.
- **Numbers don't match the console:** check the date range and attribution window (7-day vs 14-day) and whether your
  export includes halo sales. The answer's "How computed" line shows what it used.
- **It says it can't judge recent days:** the search term report has no daily split. Attach a daily or campaign report.
- **It asks for your margin:** reply with price, Amazon fees and cost of goods (or a CM2% figure).
- **Your data stays with you:** nothing here uploads anything; the files go only to the AI tool you attach them to.

## Where you can use it

| Where | How | Notes |
|---|---|---|
| **Claude Code** | Install the plugin, or copy the folder to `~/.claude/skills/` | Loads automatically when you ask about ads. |
| **Claude apps (claude.ai, Desktop)** | Upload `dist/amazon-ads-analyst.zip` as a skill | Attach CSV exports in the chat. |
| **Claude API / Agent SDK** | Put the paste file in the system prompt | This is how `run_eval.py --runner api` does it. |
| **ChatGPT, Cursor, VS Code, Codex, Grok, others** | Paste `dist/amazon-ads-analyst-paste.md` into their instructions | Plain Markdown; no skill loader needed. Only tested with Claude. |
| **Any analyst, no AI** | Read `reference/metrics.md` and `reference/pitfalls.md` | They work as a standalone cheat sheet. |

## What's in this repo

| Path | What |
|---|---|
| `skills/amazon-ads-analyst/` | The skill: `SKILL.md` plus `reference/` (metrics, pitfalls, decision recipes, MCP tool map) |
| `dist/` | Ready-to-use downloads (zip for Claude, one-file paste version). Rebuild with `python scripts/build_dist.py` |
| `.claude-plugin/`, `.mcp.json` | Claude Code plugin + marketplace manifest; configures the Laurence docs and data MCP servers |
| `mock_mcp/` | `[MOCK]` read-only MCP server over synthetic data, shaped like Laurence's data areas |
| `fixtures/`, `evals/` | Synthetic "Northwind Kitchen" data, 22 test questions with computed answers, runner and grader |
| `demo/DEMO.md` | 2-minute demo script |

## Who needs what

| Thing | Who | Needs |
|---|---|---|
| Use the skill with your exports | Anyone | Any AI tool that takes instructions or skills. No keys. |
| Look up definitions via `laurence-docs` MCP | Anyone | Nothing; public |
| Live account data via `laurence` MCP | Laurence customers | Laurence login (OAuth) or `lmcp_` token |
| Run the evals | Anyone | An Anthropic API key (`--runner api`, a few dollars) **or** a logged-in Claude Code CLI (`--runner claude-code`, no key) |
| Grade prose answers (`--judge`) | Anyone | Anthropic API key |

## Quickstart: run the evals

```bash
pip install -e . pytest          # or: uv sync
python -m pytest -q              # grader, mock server and formula tests
python evals/run_eval.py --split dev --limit 5 --runner claude-code     # no API key, uses `claude -p`
python evals/run_eval.py --split dev --limit 5 --runner api             # needs ANTHROPIC_API_KEY
python evals/run_eval.py --split dev --runner claude-code --runs 2 --yes   # full run (needs --yes)
```

Results land in `evals/results/<run>/` (`answers.jsonl`, `results.md` with three illustrative answers quoted in full).
Both conditions get the same system prompt, the same mock MCP tools, the data pull date (2026-11-30) and the same
`FINAL:` instruction; the only difference is the skill. In the `claude-code` runner the skill is installed as a project
skill in a throwaway working directory for the skill condition only and the model has to choose to load it, as in real
use; the runner records whether it did (`skill_invoked`).

Run the mock server alone: `python mock_mcp/server.py` (stdio). Tools: `get_ad_performance`, `get_search_terms`,
`get_sales_and_products`, `get_hourly_traffic`, `get_profit_and_customers`, `get_account_changes`, `get_data_freshness`.

## Results (dev split, 22 questions, 11 marked as traps)

Graded with `grade.py --judge` (LLM judge, `claude-sonnet-5-5`, for `must_mention` / forbidden-text checks) on top of the
deterministic number/set checks. Judge output is itself model-graded: spot-check `results-judged.md` before quoting it.

| Model (runner: claude-code) | Runs | Condition | Pass | Trap questions passed |
|---|---|---|---|---|
| Sonnet | 1 | baseline | 16/22 (73%) | 10/11 |
| Sonnet | 1 | **skill** | 18/22 (82%) | 11/11 |
| Haiku | 2 | baseline | 27/44 (61%) | 18/22 (82%) |
| Haiku | 2 | **skill** | 38/44 (86%) | 22/22 (100%) |

No answer on either model fell for a known wrong value (`must_not`). Per-question tables: `results-judged.md` in
`evals/results/sonnet-dev-1run/` and `evals/results/haiku-dev-2runs/` (`results.md` there is the earlier
deterministic-only grade).

**Read this honestly.** The target was "skill beats baseline by at least 20 points on dev trap questions":
Haiku +18 points (82% to 100%), Sonnet +9 (one question), so **it is just under the bar on Haiku and not
demonstrated on Sonnet**. Most baseline misses are not wrong arithmetic but missing the point a rubric asks for:
not saying Nov 29 is unsettled (D04, Haiku run 1), not stating the L / horizon in breakeven CAC (D13), not noting both
windows are settled and the before/after isn't causal (D18), giving no min-clicks advice for wasteful terms (D11),
and answering `unknown` with no number (D08). The skill's answer format (answer, "How computed", "Caveats") is what
makes those points show up. One Sonnet run, two Haiku runs, a model judge: differences of a question or two are noise,
and I did not tune SKILL.md against these results.

Known grader quirks (identical in both conditions): D19 (set of changes) expects each
change spelled out in the `FINAL:` line but models often put "5" there, and D22 expects the winning group's name in
`FINAL:` but models often put the profit figure. Both fail in both conditions for that reason, not for wrong math.

The held-out split (`evals/heldout.yaml`) is not in this copy, so it has **not** been run; it is to be run
once at the end and reported separately. Single runs and small samples: treat differences of one question as noise.

## Tested on a real account

I also ran it on real exports from one live seller account (a Sponsored Products search term report, a campaign report
and a Seller Central sales dashboard; INR, ~1 month; not included in this repo). Both baseline and skill got the
arithmetic right (ROAS 13.23 from totals vs 8.64 for the mean of the per-row ROAS column, which neither fell for). The
skill added the profit framing, unsettled-days and halo-sales caveats, "ACOS undefined" for zero-sales terms, and
noticed that the report has per-row date ranges, so it can't answer "how did the last 4 days do". The first run showed
the skill didn't know Amazon's newer export format, so `SKILL.md` now covers it. Single run, one account: an
observation, not a benchmark.

## Skill design

- `SKILL.md` (about 130 lines): mindset, a mandatory pre-answer checklist, hard rules, formula table, answer format,
  data usage (MCP vs BYO exports).
- `reference/metrics.md`: every formula with a worked example and common misreads (in our own words; Dictionary linked).
- `reference/pitfalls.md`: 15 pitfalls with wrong-vs-right and how to detect each.
- `reference/decision-recipes.md`: step-by-step playbooks for scenarios S1-S10 plus bring-your-own-CSV.
- `reference/mcp-tool-map.md`: question type to Laurence MCP data area. Exact tool names are discovered at runtime.

Where the docs are silent (for example how many extra orders L to assume in breakeven CAC), the skill tells the agent
to state its assumption instead of inventing a number. Definitions are restated, not copied; see Laurence's
[Dictionary](https://www.laurence.com/docs/overview/dictionary.md) and
[Measuring Results](https://www.laurence.com/docs/amazon/measuring-results.md).

## Changes to provided files

`evals/grade.py --judge` was broken against current models, so I made three small edits: removed `temperature=0`
(rejected by current models), read only text blocks from the response (current models can return thinking blocks) with
`max_tokens=2000`, and changed the default judge from the retired `claude-sonnet-4-5` to `claude-sonnet-5-5`.
Nothing else in `grade.py`, `fixtures/` or `evals/dev.yaml` was changed.

## Regenerating data

`python scripts/build_fixtures.py` and `python scripts/build_questions.py` regenerate `fixtures/` and `evals/*.yaml`
deterministically (seed 42). They were not changed or re-run in this build.

## License

MIT. No Laurence logo or branding is used.
