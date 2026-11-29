# Model format and starter model

## JSON format used by `score.py backtest`

```json
{
  "name": "B2B score v1",
  "cap": 100,
  "rules": [
    {"lane": "fit", "column": "Job Title Seniority", "op": "in", "value": ["VP", "C-level", "Director"], "points": 15, "why": "3.1x lift"},
    {"lane": "fit", "column": "Company Size", "op": ">=", "value": 200, "points": 10},
    {"lane": "fit", "column": "Email", "op": "regex", "value": "@(gmail|yahoo|hotmail|outlook)\\.", "points": -20, "why": "personal email"},
    {"lane": "engagement", "column": "Demo Request", "op": "==", "value": "yes", "points": 40},
    {"lane": "engagement", "column": "Pricing Page Views", "op": ">=", "value": 2, "points": 15},
    {"lane": "engagement", "column": "Email Clicks 90d", "op": "per", "value": 1, "points": 2, "max": 10}
  ]
}
```

Ops: `==`, `!=`, `in`, `not in`, `contains`, `regex`, `>=`, `<=`, `>`, `<`, `exists`, and `per` (points × value, capped by `max`). Text comparisons ignore case. A missing or blank value never matches, except for `!=`, `not in` and `exists` (which is false).

## Starter model (no historical data)

| Lane | Signal | Points | Note |
|---|---|---|---|
| Fit | Seniority VP / C-level | +15 | Adjust to who signs |
| Fit | Seniority Director / Manager in the buying function | +10 | |
| Fit | Target industry | +10 | |
| Fit | Target company size band | +10 | |
| Fit | Target country / region | +5 | |
| Fit | Personal email domain (B2B) | −20 | |
| Fit | Student, job seeker, competitor, vendor | −50 | Use a negative lane, or exclude entirely |
| Engagement | Demo / contact / pricing request | +40 | Often routes directly, regardless of score |
| Engagement | Pricing page view | +10 each, max 20 | |
| Engagement | Webinar attended | +10 | Registered only: +3 |
| Engagement | Content download | +5 each, max 15 | |
| Engagement | Email click | +2 each, max 10 | Ignore opens (Apple Mail Privacy Protection inflates them) |
| Engagement | Careers page view | −10 | |
| Decay | No engagement in 30 days | −10 | Or let engagement points expire after 90 days |

Starting MQL threshold: fit ≥ 25 AND total ≥ 60. Hand-raisers route directly, whatever the score.

## Guardrails
- Keep fit and engagement as separate scores; combine them only for the MQL rule.
- Cap engagement so a heavy content consumer with no fit can't become an MQL.
- Decay engagement, or old activity keeps inflating the score.
- Document every rule's reason and evidence.
