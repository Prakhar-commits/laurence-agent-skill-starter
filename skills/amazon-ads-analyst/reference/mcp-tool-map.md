# Laurence MCP: question → data area

The Laurence MCP is read-only and scoped to one company per connection. **Exact tool names must be discovered at
runtime** from the connected server (list its tools); the names below are areas, not tool names. This map is based on the
public [Connect with MCP](https://www.laurence.com/docs/laurence-for-agents/mcp.md) page; the live server is untested by this
project.

| Question type | Data area | Notes |
|---|---|---|
| Spend, ad sales, orders, ROAS, CPC by day/month; branded vs non-branded; placement; hourly traffic | Ad performance | Check window/ad type. Hourly stream is restated (sum corrections; gaps = no data). |
| What shoppers searched, cost and sales per search | Search terms | Aggregate by term over a settled period; zero-sales terms → ACOS ∞. |
| Total sales, daily revenue, BSR, product details, inventory, deals/coupons | Sales and products | Total sales are the TACOS denominator; align days with ads data. Price/fees/COGS give CM2%. |
| Campaigns, ad groups, keywords, negatives, which campaigns advertise a product | Campaigns and targeting | Use to map a term/campaign to a product. |
| Search volume, share of impressions/clicks/purchases | Market | Demand context; not account performance. |
| Margins, net profit, CAC, long-term customer value | Profit and customers | Source for CM2%, cohorts, L, LTV. |
| Keywords added/paused, bid changes, target history, KPI scorecard | What Laurence did | For "what changed / did it work". Pair with ad performance on settled windows. |
| Slack channel, call notes | Your account | Context only. |
| Where things are on the platform, what a number means | The platform | Definitions for platform numbers. |

## Usage rules
1. Discover tools at connection time; never invent names or arguments. Read each tool's description.
2. Confirm company/profile/marketplace first if the connection could see more than one.
3. Find the **data pull date** (freshness tool, or latest date returned) to judge settlement.
4. Prefer raw rows or plain sums; compute ratios yourself from totals. If a tool returns ratios, check their period and
   window before reusing, and don't average them.
5. Keep requests narrow (date range, filters) rather than pulling everything.
6. For definitions, use the public docs MCP at `https://www.laurence.com/docs/mcp` (`laurence-docs`) or fetch a page as
   Markdown by appending `.md`; the index is `https://www.laurence.com/docs/llms.txt`.
7. If the data you need isn't exposed, say so and ask the user for an export instead of guessing.
