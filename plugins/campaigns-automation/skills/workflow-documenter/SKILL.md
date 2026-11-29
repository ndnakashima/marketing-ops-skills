---
name: workflow-documenter
description: Turn a marketing automation workflow into plain-English documentation with a risk review. Use when someone shares a screenshot, export, description or connector access to a HubSpot workflow, Marketo smart campaign, Salesforce Flow, Pardot Engagement Studio program, Klaviyo flow, Zapier or n8n automation and asks to document it, explain what it does, audit it, hand it off, or figure out why it fired. Produces a one-page doc covering trigger, steps, data changes, owner, dependencies, and what could break.
---

# Workflow Documenter

By Naomi D. Nakashima · helpmenaomi.com

Nobody documents workflows until the person who built them leaves. This skill turns whatever the user can share (screenshots, an export, a description, or a connected CRM) into a doc a new teammate can read in two minutes, plus an honest list of what could go wrong.

## 1. Gather the workflow

Take whatever is available, in this order of preference:
1. **A connected CRM tool** (for example a HubSpot connector with workflow read access): pull the workflow definition directly.
2. **Screenshots** of the canvas, with every branch expanded. Ask for the enrollment trigger and settings panels too, because re-enrollment and suppression live there.
3. **An export or JSON** from the platform or automation tool.
4. **A description** from the user. Document it, and mark every detail you couldn't see as "unconfirmed."

If something is cut off or unreadable, list exactly what's missing rather than guessing. Things often hidden: re-enrollment settings, suppression lists, goal criteria, branch "else" paths, delay time zones, and the execution window (business hours only).

## 2. Read it like an auditor

Work out:
- **Trigger:** what enrolls a record, and whether records can re-enroll (and on which properties).
- **Path:** every step in order, every branch with its condition, and the else path.
- **Writes:** every property or field it sets, clears or copies, and every list, owner, task, deal or record it creates. These are what other teams feel.
- **Sends:** every email, SMS, internal notification or webhook, and to whom.
- **Exits:** goals, unenrollment triggers, suppression.
- **Dependencies:** the properties, lists, forms, emails, users and integrations it relies on. If any of them is renamed or deleted, the workflow breaks.

## 3. Run the risk checklist

Check every item in `references/risk-checklist.md` and include only the ones that apply, each with the step it's on and a fix.

## 4. Write the doc

Use this structure. Keep it to one page where possible: plain verbs, no platform jargon without a gloss.

```
# [Workflow name]
**What it does:** one sentence a sales rep would understand.
**Owner:** [name or "unknown, assign one"] · **Platform:** · **Status:** on/off · **Last reviewed:** [today]

## When it runs
Trigger, re-enrollment, execution window, suppression.

## What happens
Numbered steps. Branches as nested bullets, each with its condition and the else path.

## What it changes
Table: Field or object | Change | Step

## What it sends
Table: Message | Audience | Step

## Depends on
Properties, lists, forms, emails, users, integrations.

## Risks and fixes
Ranked: High / Medium / Low, each with the step and the fix.

## Open questions
Anything unconfirmed, and who would know.
```

Offer it as a doc they can keep, and offer to document the next workflow in the same format so the set stays consistent.

## When the user asks "why did this fire?"

Trace a single record through the trigger and branches using the record's property values (ask for them, or read them via a connector). Say which condition matched at each step, and where the path would have gone differently.
