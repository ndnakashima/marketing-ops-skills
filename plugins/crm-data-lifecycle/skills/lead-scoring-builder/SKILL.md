---
name: lead-scoring-builder
description: Build, back-test or fix a lead scoring model for HubSpot, Marketo, Salesforce or Pardot. Use when someone asks to create a lead score, set MQL thresholds, decide fit vs engagement points, figure out why scoring sends sales junk, or check whether their current score predicts anything. Analyzes historical lead data to find which attributes and behaviors actually predict pipeline, back-tests the model, and recommends a threshold.
---

# Lead Scoring Model Builder

By Naomi D. Nakashima · helpmenaomi.com

Most lead scores are built from opinions ("director-level is worth 10 points") and never checked. This skill builds the score from the company's own history: which leads became opportunities, and what they had in common. Then it back-tests the model before anyone turns it on.

## Two paths

- **With historical data (best):** an export of leads from the last 6–24 months, with attributes, behaviors, and an outcome column (became an opportunity / SQL / customer: yes or no). Aim for at least 30 positive outcomes; fewer, and the analysis is directional only. Say so.
- **No data yet:** build a starter model from `references/starter-model.md` and the user's ICP. Label it a hypothesis, and plan a back-test once 90 days of outcomes exist.

## Steps (with data)

1. **Inspect** the columns. Agree on the outcome definition: opportunity created is usually better than closed-won, because there are more positives. Leave out anything recorded *after* the outcome (e.g., "meetings booked" when meetings come after opportunity creation). That's leakage, and it makes any model look brilliant.
2. **Find predictors:**

   ```bash
   python3 scripts/score.py analyze leads.csv --outcome "Became Opportunity" --positive yes \
     --columns "Job Title Seniority,Industry,Company Size,Country,Lead Source,Pricing Page Views,Demo Request"
   ```

   For each value of each column (numbers are split into bands), it reports volume, conversion rate, and lift against the baseline, plus suggested points. Values with too few records are marked.
3. **Draft the model** as JSON: fit rules (who they are) and engagement rules (what they did), kept separate. Use `references/starter-model.md` for the format and the guardrails: negative points, decay, caps.
4. **Back-test:**

   ```bash
   python3 scripts/score.py backtest leads.csv --model model.json --outcome "Became Opportunity" --positive yes
   ```

   It scores every historical lead and shows conversion by score band. For each candidate threshold it shows how many MQLs you'd get, their conversion rate, and the share of all conversions you'd catch. It also writes `scored.csv`.
5. **Pick the threshold** with the user, using sales capacity: MQLs per month the team can actually work within the SLA. A good threshold catches most conversions at a conversion rate clearly above the baseline.

## Deliver

- The model as a table (rule, points, why, evidence: lift and volume) plus the JSON.
- The back-test table and the recommended threshold, with expected MQL volume per month.
- A build plan for their platform: score properties (separate fit and engagement scores are easier to debug), the decay rules, the MQL workflow, and a report comparing score bands with outcomes, to re-check every quarter.
- Caveats: sample size, leakage you excluded, and attributes with sparse data.

## Rules

- Correlation from history isn't a guarantee. Re-run the back-test quarterly.
- Never score on protected characteristics or proxies for them (age, gender, ethnicity, or the personal details those can be inferred from).
- Keep a "negative" lane: students, competitors, job seekers, personal email domains (for B2B), and unsubscribes.
