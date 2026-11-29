---
name: campaign-build-spec
description: Turn a marketing campaign request into a marketing ops build spec and QA checklist. Use when someone pastes a campaign brief, Slack request, intake form or vague ask ("we need a webinar push next month", "launch email for the new feature") and wants it scoped, ticketed, built, estimated, or checked for gaps. Covers assets, lists and suppression, forms, workflows, UTMs, CRM campaign setup, reporting, dependencies, timeline and pre-launch QA.
---

# Campaign Request → Build Spec

By Naomi D. Nakashima · helpmenaomi.com

Marketing asks in outcomes ("get 300 registrants"). Ops builds in parts (a form, a list, three emails, a workflow, a report). This skill translates the first into the second, and surfaces the questions that otherwise turn up the day before launch.

## Steps

1. **Read the request** and pull out what's already known: goal, audience, offer, channels, dates, owner, platform.
2. **Ask the gaps in one message.** Use `references/intake-questions.md` and ask only the questions whose answers change the build, most important first, at most eight. If the user says "just draft it," make sensible assumptions and list them at the top of the spec.
3. **Pick the pattern.** Use the matching campaign type in `references/campaign-patterns.md` (webinar, gated content, product launch, event, newsletter, nurture, re-engagement, promo) as the skeleton, then adjust it to the request.
4. **Write the spec** using the structure below. Be specific: name every list, email, form and field, using the team's naming convention if they gave one, otherwise `yyyy-mm_type_name`.
5. **Hand it over** as a doc. If the user's work tool is connected (Asana, Jira, Linear, Monday, a HubSpot or Salesforce task tool), offer to create one ticket per build item, but only after they approve the spec.

## Spec structure

```
# [Campaign name] — build spec
Requested by · Ops owner · Launch date · Platform(s) · Status: draft

## Goal and how we'll measure it
One line goal. Primary metric, and where it's reported.

## Assumptions
Anything decided without an answer. Delete as they're confirmed.

## Audience
Include: list or segment definition, with criteria.
Exclude: suppression (customers? open opps? unsubscribed? competitors? employees? recently emailed?).
Estimated size, if a connector can tell you.

## Build items
Table: # | Item | Type | Details | Owner | Due | Depends on
(forms, landing pages, emails, lists, workflows, CRM campaign, UTMs, lead source values, sales alerts, reports)

## Data and tracking
CRM campaign and member statuses, lead source/original source handling, UTM set (source/medium/campaign/content per link), hidden form fields, attribution notes.

## Sales handoff
Who gets alerted, when, with what context. SLA.

## Timeline
Working back from launch: content due, build complete, QA, approvals, send/launch, follow-up.

## QA checklist
From references/qa-checklist.md, only the items that apply.

## Open questions
Question | Who decides | Needed by
```

## Estimating effort

If asked for an estimate, size each build item S / M / L (S = under 1 hour, M = half a day, L = a day or more), and add QA as 20% of build time. Say these are rough, and that the team's own history is the better guide.

## Don'ts

- Don't invent offer details, dates or legal language. Leave them as open questions.
- Don't skip suppression. It's the item most often missed, and the one that hurts most.
