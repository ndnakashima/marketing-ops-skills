# System notes

Platform behavior changes; confirm each point in the account before building.

## HubSpot
- Default lifecycle stages: Subscriber, Lead, Marketing Qualified Lead, Sales Qualified Lead, Opportunity, Customer, Evangelist, Other. Check whether the account's edition lets you rename, add or reorder stages before designing custom ones.
- Lifecycle stage only moves forward through most automatic updates. To move it backward, a workflow has to clear the property first, then set the new value.
- HubSpot records "Date entered [stage]" and "Date exited [stage]" properties automatically, which the funnel reports use.
- Lead status has default values (New, Open, In progress, Open deal, Unqualified, Attempted to contact, Connected, Bad timing) and can be edited.
- Some Sales Hub editions add a separate Leads object with its own pipeline. Decide whether qualification lives there or in lead status, and don't run both.
- Companies have their own lifecycle stage; by default it can sync from associated contacts and deals. Decide whether that sync is wanted.
- Build: one workflow per transition (e.g., score ≥ threshold AND fit = yes → MQL), plus a guard workflow that sets "Other" for internal domains and competitors.

## Salesforce
- No single native lifecycle field across Leads and Contacts. Common patterns: a custom "Lifecycle stage" picklist on both objects, kept in step through lead conversion field mapping; or lead status for pre-conversion and opportunity stage after.
- Capture stage timestamps with custom date fields set by Flow; field history tracking alone is awkward to report on.
- Map custom lead fields to contact fields in Lead Conversion settings, or they're lost at conversion.

## Marketo
- Revenue Cycle Modeler defines stages and transitions as a model; success paths and detours (recycle, disqualified) are first-class.
- Stage changes run through smart campaigns; keep them in one "Lifecycle" program so they're easy to audit.
- If synced to Salesforce, decide which system owns the stage, and make the other read-only.

## Backfilling the existing database
1. Snapshot current values first (an export).
2. Apply rules from the latest stage backward: customers, then open opportunities, then SQLs, and so on, so nobody gets downgraded by accident.
3. Leave unknowns in a "Needs review" status instead of forcing a stage.
4. Report counts by stage before and after, and keep the snapshot.
