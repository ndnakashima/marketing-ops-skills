---
name: martech-stack-audit
description: Audit a company's marketing technology stack, covering what's installed, what overlaps, what's missing, what's stale, and how data flows between tools. Use when someone asks to audit, map, rationalize or document their martech stack, cut tool spend, find duplicate tools or orphaned tracking tags, prep for a new marketing ops hire or agency, or compare their stack with competitors. Uses the free MarTech Stack Check MCP server to see the public stack live.
---

# MarTech Stack Audit

By Naomi D. Nakashima · helpmenaomi.com

Most teams can't list their own stack. Tools pile up, contracts auto-renew, tags stay on the site after the vendor is gone, and two teams pay for the same thing. This skill builds the inventory from two sides: what's visible from outside (live), and what the team tells you about the inside. Then it finds the waste and the risks.

## Tools

Uses the free **MarTech Stack Check** MCP server:
- Endpoint: `https://mcp.helpmenaomi.com/stack-check`
- Add it in Claude: Customize › Connectors › Add custom connector, paste the URL, leave sign-in off. Details: https://helpmenaomi.com/mcp-servers/

Its tools: `check_stack` (DNS + homepage), `check_email_stack` (email platforms from DNS), `check_page_tags` (one page's tags), `compare_stacks` (2–3 companies side by side). If they aren't connected, say once how to add the server, then work from what the user tells you and pastes.

## 1. Outside view (live)

- `check_stack` on the main domain, and on any other domains or subdomains they send email from or run sites on.
- `check_page_tags` on the pages that matter most: a top landing page, a form or demo-request page, the pricing page, and checkout or the thank-you page for ecommerce. The homepage misses tools that only load elsewhere.
- Optional: `compare_stacks` with 1–2 competitors, if they asked for it.

Report the server's confidence levels honestly: "Confirmed" vs "Likely." An SPF include alone often means an old vendor nobody removed.

## 2. Inside view (ask, in one message)

The outside view can't see the CRM, data warehouse, BI, enrichment, or internal tools. Ask for:
- The tools they know they pay for, with owner, annual cost and renewal date if they have them (a finance export of software spend is ideal).
- How data moves: which tool is the source of truth for contacts, accounts and revenue, and which integrations sync what.
- Pain points: data that doesn't match, manual exports, tools nobody uses.

## 3. Analyze

Use `references/categories.md` to place every tool in one category, then check:
- **Overlap:** two or more tools in the same job (two analytics tools, three form tools, two chat widgets).
- **Orphans:** tags on the site, or SPF and DKIM entries, for tools nobody claims or pays for. These are a security and privacy risk as well as clutter.
- **Gaps:** jobs nobody covers (no consent tool while ad pixels fire, no DMARC reporting, no enrichment feeding routing).
- **Consent:** ad and analytics pixels on pages with no consent management platform detected, for audiences in the EU, the UK or US states with privacy laws. Flag it as something to check, not a legal finding.
- **Data flow risk:** more than one tool writing the same field, no single source of truth, integrations owned by people who've left.
- **Spend:** cost per tool against usage; renewals in the next 90 days.

## 4. Deliver

1. **Stack map:** a table of Category | Tool | Found by (outside/inside) | Confidence | Owner | Cost | Renewal | Verdict (keep / consolidate / remove / investigate). Offer it as a spreadsheet.
2. **Data flow diagram:** systems as boxes, syncs as arrows, the source of truth marked. Draw it if the session can.
3. **Findings,** ranked: savings first (with dollar amounts where known), then risk (orphans, consent, data flow), then gaps.
4. **90-day plan:** what to remove, consolidate or investigate, in order of renewal dates.
5. **What we couldn't see,** and who to ask.

Don't recommend specific new vendors unless asked. Say what job needs doing, and let them choose.
