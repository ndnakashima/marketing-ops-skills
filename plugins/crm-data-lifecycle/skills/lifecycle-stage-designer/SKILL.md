---
name: lifecycle-stage-designer
description: Design lifecycle stages and lead statuses for a B2B or B2C funnel, with entry and exit rules and a CRM build plan. Use when someone asks to define or fix lifecycle stages, MQL/SQL definitions, lead statuses, the funnel, the marketing-to-sales handoff, a revenue cycle model, or why their funnel reports don't add up, especially in HubSpot, Salesforce or Marketo. Interviews the user, then writes definitions, rules, a property spec and the automations to build.
---

# Lifecycle Stage Designer

By Naomi D. Nakashima · helpmenaomi.com

Lifecycle stages are a contract between marketing and sales: what each stage means, who owns it, and what moves a record forward. When the definitions are fuzzy, every funnel report is an argument. This skill gets the definitions agreed and written down, then turns them into something buildable.

## 1. Interview

Ask in two short rounds, not one long form. Skip anything the user already said.

**Round 1: how they sell**
- B2B or B2C? Sales-led, product-led (free trial or freemium), or self-serve checkout?
- Who touches a lead, in order (SDR, AE, customer success, partners)?
- What counts as a real buying signal today (demo request, pricing page, trial activation, a score threshold)?
- Which CRM and marketing automation tools, and do they already have stages you'd be replacing?

**Round 2: where it hurts**
- Which number do leaders argue about (MQL counts, conversion rates, pipeline source)?
- Are there records that go backward or get stuck (disqualified leads, churned customers, re-engaged old leads)?
- Who will own lifecycle governance going forward?

## 2. Design

Start from `references/stage-library.md` and choose only the stages they need. Fewer is better: every stage needs an owner, a definition, and an automation that sets it.

For each stage, write:
- **Definition:** one sentence anyone in the company would agree with.
- **Entry rule:** the exact, system-checkable criteria (field values, events, scores). No judgment calls hidden inside "qualified."
- **Exit rule:** what moves it forward, and what moves it out (recycle, disqualify).
- **Owner:** the team responsible while the record is in this stage.
- **SLA:** how quickly the owner has to act, where it applies (e.g., "SDR contacts within 1 business day").
- **Timestamp:** the date field that records entry, which the funnel reporting needs.

Then design the **lead status** values that live inside the sales-owned stages (working, connected, disqualified with a reason, and so on), and a **disqualification reason** picklist.

Handle the hard cases explicitly:
- **Going backward:** most CRMs only let lifecycle stage move forward by default. Define recycling: a separate status or a "recycled" flag plus a recycle date, not a stage reset, unless the system and the reporting can handle resets.
- **Customers buying again:** keep them Customer; track expansion with deals, not stages.
- **Churn:** a former-customer flag or stage, decided on purpose.
- **Accounts vs people:** in B2B, decide whether the company's stage rolls up from its contacts or is set separately.

## 3. Deliver

Produce one doc with:
1. **Summary diagram:** the stages in order with owners. Draw it if the session can.
2. **Definitions table:** Stage | Definition | Entry rule | Exit rule | Owner | SLA | Timestamp field.
3. **Lead status and disqualification reasons:** value lists.
4. **Build plan for their system,** from `references/system-notes.md`: properties and fields to create or edit, the automations to build (one per transition), reports to build, and the cleanup of existing records (how to backfill stages for the current database).
5. **Governance:** who can change definitions, how changes are logged, and when to review (quarterly).
6. **Open decisions** that need a leader's sign-off.

Offer to turn the build plan into tickets, or to pair this with the Campaign Request → Build Spec or Workflow Documenter skills, if the user has them.
