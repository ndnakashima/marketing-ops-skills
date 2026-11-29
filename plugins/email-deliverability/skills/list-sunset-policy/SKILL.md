---
name: list-sunset-policy
description: Decide who to stop emailing, and when. Use when someone asks about list hygiene, inactive or unengaged subscribers, a sunset or suppression policy, a re-engagement or win-back campaign, list cleanup to cut ESP costs, or improving deliverability by mailing fewer people. Analyzes an engagement export, sizes each inactivity tier with Apple Mail Privacy Protection in mind, writes the policy, and outputs ready-to-import segments.
---

# List Sunset Policy

By Naomi D. Nakashima · helpmenaomi.com

Mailing people who never engage hurts inbox placement for everyone else on the list, and it costs money on every contact-based ESP plan. But cut too hard and you lose buyers who read without clicking. This skill sizes the problem from the user's own data, then writes a policy with a re-engagement step before anyone is suppressed.

## 1. Get the export

Ask for one row per subscriber, with as many of these as they have:
- email (required)
- last click date (the most reliable signal)
- last open date (inflated by Apple Mail Privacy Protection, so it's a weak signal)
- signup / created date
- last purchase or last conversion date (customers are handled separately)
- last site visit or login date (if the ESP or CRM tracks it)
- source, and whether they're a customer

Also ask: the **purchase or sales cycle** (how long between purchases or deals), and the **sending frequency**. These set the windows: a weekly-sender store with a 60-day buying cycle sunsets much faster than a B2B company with a 9-month cycle.

## 2. Run the analysis

```bash
python3 scripts/sunset.py subscribers.csv --email Email --click "Last Click" --open "Last Open" \
  --signup "Created" --purchase "Last Order" --visit "Last Visit" \
  --active 90 --at-risk 180 --dormant 365 --grace 30 --out segments
```

Only `--email` and at least one date column are required. Windows are in days; match them to the cycle. `--grace` keeps brand-new signups out of the never-engaged group. Dates in most common formats are read; `--asof 2026-11-30` sets "today."

It assigns every subscriber to a tier, using the **strongest real signal**: the most recent click, purchase or visit. A recent open with no other signal moves someone up only one tier, and is flagged as "opens only."

| Tier | Meaning |
|---|---|
| Active | Real engagement within the active window |
| Cooling | Last real engagement between the active and at-risk windows |
| At risk | Between the at-risk and dormant windows |
| Dormant | Past the dormant window |
| Never engaged | Signed up before the grace period and has no signal at all |
| Opens only | Recent opens but no click, purchase or visit; may be MPP noise, may be quiet readers |

Outputs: `segments/summary.json`, one CSV per tier, and `segments/all_tiers.csv` (email + tier + days since engagement) for import as a property.

## 3. Write the policy

Use `references/policy-template.md`. Make it specific: the windows, what each tier gets (frequency, content), the re-engagement series for At risk and Dormant, and the exact rule that suppresses someone.

Defaults to propose (adjust to the cycle):
- **Active:** full program.
- **Cooling:** reduce frequency, send the best content only.
- **At risk:** a 2–3 email re-engagement series over 2–3 weeks, with a clear "stay subscribed" click.
- **Dormant / Never engaged:** a final win-back or last-chance email, then suppress anyone who doesn't click or buy. Suppress, don't delete: keep the record, stop the mail.
- **Opens only:** keep sending at reduced frequency, but don't count them as engaged for list-health reporting.
- **Customers:** never sunset purely on email engagement; move them to transactional and high-value sends only.

## 4. Report

- Tier sizes and shares (a chart if the session can draw one).
- The expected effect: contacts suppressed, the ESP plan tier they'd drop to (if they share pricing), and the deliverability reasoning (fewer sends to non-engagers means lower complaint and trap risk).
- The policy doc, and the segment files to import.
- A note on what the data can't tell you: opens under MPP, people who read in a preview pane, and offline buyers.
