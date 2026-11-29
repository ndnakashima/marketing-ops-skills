---
name: email-program-business-case
description: Build the business case for an ecommerce email or lifecycle program, such as new flows, more campaigns, a deliverability fix, or headcount or tools to run it. Use when someone asks what email is worth, how much revenue an abandoned cart, welcome or post-purchase flow would bring in, how to justify an email hire or platform, or needs an exec one-pager on email ROI. Uses the free Email Revenue Case MCP server for benchmark-backed ranges with the math shown.
---

# Email Program Business Case

By Naomi D. Nakashima · helpmenaomi.com

Leaders don't fund "better email." They fund a number with a range, a plan, and a way to check it. This skill produces that: a sourced revenue estimate with every step of the math shown, framed as a one-page ask.

## Tools

Uses the free **Email Revenue Case** MCP server:
- Endpoint: `https://mcp.helpmenaomi.com/email-revenue-case`
- Add it in Claude: Customize › Connectors › Add custom connector, paste the URL, leave sign-in off. Details: https://helpmenaomi.com/mcp-servers/

Its tools: `build_program_case` (several flows plus campaigns in one case), `estimate_flow_revenue`, `estimate_campaign_revenue`, `estimate_deliverability_lift`, and `list_benchmarks`. If they aren't connected, say once how to add the server. Then work only from the user's own numbers. Don't invent benchmark figures from memory.

The server's benchmarks are for **ecommerce**: Klaviyo flow revenue per recipient by order value and store size, and Omnisend campaign averages. For B2B or subscription businesses, say the benchmarks don't fit, and build the case from the user's own funnel numbers instead (leads → pipeline → revenue).

## 1. Get the inputs (one message)

Required: average order value. Then whatever they have, best first:
- Annual revenue (picks the right benchmark band).
- Per flow: people entering per month, or better, flow emails delivered per month from the ESP.
- Campaigns: list size and sends per month; their own click or conversion rates if known.
- For a deliverability case: current monthly email revenue and an inbox placement estimate (current and target).
- What they're asking for: build flows, add an email marketer, switch platforms, fix authentication. And what it costs.

## 2. Run the numbers

- Several flows, or flows plus campaigns → `build_program_case`.
- One flow → `estimate_flow_revenue`. Pass `revenue_per_recipient` if they know their own; it replaces the benchmark.
- Deliverability fix → `estimate_deliverability_lift`.
- Already running flows → compare their actual revenue per recipient with `list_benchmarks` to show where they sit (below the 25th percentile is the opportunity).

Keep the server's output as it is: its ranges, steps and sources. Don't round away the low end.

## 3. Write the one-pager

```
# [The ask in one line, e.g. "Build three core flows: $250K–$850K/yr in attributed revenue"]

## The opportunity
Low / mid / high per year, one line on where it comes from.

## The ask
What we need (build time, tool, headcount), what it costs, and payback at the LOW estimate.

## How the number was built
The server's table, the key assumptions, and the sources.

## What could make it lower
Attribution vs. incrementality, flow exits, list health, seasonality.

## How we'll know
Plan: launch dates, the metric (flow revenue per recipient vs. benchmark), and a holdout test
(e.g. 10% of entrants get no flow for 60 days) to measure lift, not just attribution.

## Timeline
Build, launch and first read-out dates.
```

Payback at the low estimate is the line that persuades finance. Always calculate it: cost ÷ low monthly estimate = months to pay back.

## Rules

- Call it **attributed** revenue. Some buyers would have bought anyway; the holdout test is how you find out how many.
- Show ranges, never a single number.
- Cite the benchmark sources the server returns.
