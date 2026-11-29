---
name: deliverability-triage
description: Diagnose why marketing or transactional email is landing in spam, getting blocked, bouncing or seeing opens drop, and give a ranked fix plan. Use when someone says emails are going to spam or promotions, open rates fell, Gmail or Outlook is rejecting or deferring mail, they got a bounce or block message, or asks about SPF, DKIM, DMARC, BIMI, sender reputation, Google Postmaster Tools, warming a domain or IP, or the Gmail/Yahoo/Microsoft bulk sender rules. Uses the free Deliverability Check MCP server for live DNS checks when connected.
---

# Deliverability Triage

By Naomi D. Nakashima · helpmenaomi.com

"Our emails are going to spam" has about six possible causes, and most people start fixing the wrong one. This skill works through them in order of likelihood and evidence: authentication first (quick to check, often the culprit), then reputation, then list, then content. Everything goes into one ranked plan.

## Tools

This skill works best with the free **Deliverability Check** MCP server, which live-checks SPF, DKIM, DMARC, MX and BIMI and ranks fixes:
- Endpoint: `https://mcp.helpmenaomi.com/deliverability-check`
- Add it in Claude: Customize › Connectors › Add custom connector, paste the URL, leave sign-in off. Details: https://helpmenaomi.com/mcp-servers/

If its tools are available (`audit_domain`, `check_spf`, `check_dkim`, `check_dmarc`, `check_mx`, `check_bimi`, `explain_record`), use them. Don't guess DNS from memory; records change. If they aren't available, tell the user once how to add the server, then continue with what they can paste (DNS records, bounce messages, headers).

## 1. Get the facts (one message)

- Sending domain(s), and the "From" address.
- Which platform sends (HubSpot, Klaviyo, Marketo, SendGrid, Google Workspace...), and whether there's more than one.
- Volume per day, and roughly how much goes to Gmail, Yahoo and Outlook addresses.
- What changed recently: new platform, new domain, list import, big volume jump, a new type of email.
- The symptom: spam folder, promotions tab, bounces/blocks (paste the bounce text), or just lower opens.
- Ideally: full headers from a message that landed in spam (Gmail: ⋮ › Show original).

## 2. Work through the layers

**A. Authentication** (run `audit_domain` on the From domain)
- SPF exists, includes every sending platform, and stays under 10 DNS lookups.
- DKIM signs with the From domain (or an aligned subdomain) on every platform, not the platform's shared domain.
- DMARC exists; for bulk senders, at least `p=none`, and SPF or DKIM is aligned with the From domain.
- From headers: check `Authentication-Results` for spf=, dkim=, dmarc= pass, and which domain each passed on.

**B. Bulk sender requirements** (if 5,000+ a day to Gmail or Yahoo, or a lot of Outlook.com volume)
- See `references/mailbox-rules.md`: SPF and DKIM, DMARC, alignment, one-click unsubscribe, honoring unsubscribes within 2 days, and the spam complaint rate threshold.

**C. Reputation**
- Google Postmaster Tools: domain reputation, spam rate, and authentication charts. Ask if it's set up; if not, it's step one, because it's the only first-party view of Gmail.
- Recent volume spikes, a new domain or IP with no warm-up, or a shared IP pool with bad neighbors.
- Blocklists: check the bounce text first, since the major lists name themselves in rejections. Point the user to the list's own lookup page rather than running bulk queries.

**D. List**
- Where the addresses came from (purchased, scraped or old lists are the most common root cause).
- Engagement: are they still sending to people who haven't clicked in 6+ months? Note that Apple Mail Privacy Protection inflates opens, so use clicks.
- Bounce rate and spam traps: a sudden rise in hard bounces suggests an old or bought segment.

**E. Content and sending patterns** (last, and least often the cause)
- Link domains (shorteners, domains with bad reputations), image-only emails, broken HTML, a mismatch between From name and content.
- If the Email Preflight skill is available, run it on the email.

## 3. Deliver the plan

Write:
1. **Diagnosis:** the most likely cause in one or two sentences, with the evidence.
2. **Fix now (this week):** ranked, each with the exact record or setting to change. Use `explain_record` to check a new record before they publish it.
3. **Fix next (this month):** reputation and list work, such as sunset policy, re-permission, warm-up schedule, Postmaster Tools.
4. **Monitor:** what to watch, with thresholds, and when to re-check.
5. **What we couldn't verify,** and what would confirm it.

Keep DNS changes copy-paste ready. Remind them: DMARC moves from `p=none` to `quarantine` to `reject` only after reports show all legitimate senders passing.

## Don'ts
- Don't tell them to change the subject line or remove "spammy words" before checking authentication and reputation.
- Don't recommend a dedicated IP for low volume; it usually makes things worse.
