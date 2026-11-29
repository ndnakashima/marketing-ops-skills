---
name: crm-migration-mapper
description: Plan a CRM or marketing automation migration and build the field-mapping workbook. Use when someone is moving between HubSpot, Salesforce, Marketo, Pardot (Account Engagement), Dynamics, Pipedrive, Zoho or an ESP, or asks for a migration plan, field mapping, data mapping, object mapping, picklist mapping, cutover plan, or "what do we bring over." Produces an Excel workbook with objects, fields, picklist translations, what to leave behind, and a cutover checklist.
---

# CRM Migration Mapper

By Naomi D. Nakashima · helpmenaomi.com

Most migrations go wrong in the mapping, not the move: a picklist that doesn't translate, a field nobody owns, history that silently doesn't come over. This skill builds the mapping workbook that keeps those decisions visible, with an owner for each one.

## Steps

1. **Scope.** Ask, in one message:
   - Source and target systems, and the target edition if it limits objects (custom objects, for example).
   - Which objects are moving: contacts/leads, companies/accounts, deals/opportunities, activities, campaigns/programs, lists, custom objects.
   - What they can share: a field export from each system (HubSpot: Settings › Properties › Export; Salesforce: Object Manager or a schema export; Marketo: Admin › Field Management › Export). Without exports you can still draft from the standard objects in `references/system-objects.md`, but label every row "standard field, confirm."
   - The cutover date and whether both systems run in parallel for a while.
2. **Map objects first**, then fields. Use `references/system-objects.md` for the standard correspondences and the traps for each pair of systems.
3. **Map fields.** For each source field, set: target field (existing or new), type in each system, transform rule, picklist yes/no, decision (migrate / transform / merge / leave behind), owner, and notes. Be strict:
   - Fields with no data in the last 12 months, no reports and no workflows using them → propose leaving them behind, and say why.
   - Two source fields feeding one target → spell out which wins.
   - Type changes (text → dropdown, multi-select → single) always need a transform rule.
4. **Picklists.** For every picklist or dropdown, list each source value and its target value. Values with no match get flagged, never dropped quietly.
5. **Build the workbook.** Write the mapping as JSON (shape below) and run:

   ```bash
   python3 scripts/build_workbook.py mapping.json --out migration-map.xlsx
   ```

   It creates tabs for Summary, Objects, Fields, Picklists, Leave behind, Cutover checklist and Open questions, with filters, frozen headers, and dropdowns on Decision and Status.
6. **Report back:** counts by decision, the riskiest five mappings, the open questions that need an owner, and what to test in a pilot import.

## JSON shape

```json
{
  "project": "Marketo to HubSpot", "source": "Marketo", "target": "HubSpot", "cutover": "2026-03-01",
  "objects": [{"source": "Lead/Person", "target": "Contact", "records": 182000, "notes": "Dedupe on email first"}],
  "fields": [{"object": "Contact", "source_field": "Lead Source", "source_type": "string", "target_field": "Original Source Detail (custom: lead_source)",
              "target_type": "dropdown", "transform": "Map values per Picklists tab", "decision": "transform", "owner": "Marketing ops", "notes": ""}],
  "picklists": [{"field": "Lead Source", "source_value": "Web - Form", "target_value": "Website form", "notes": ""}],
  "leave_behind": [{"item": "Marketo Lead Score (legacy)", "reason": "Replaced by new HubSpot score", "archive": "CSV export kept in Drive"}],
  "checklist": [{"phase": "Before", "task": "Freeze field creation in source", "owner": "Ops", "due": "2026-02-15"}],
  "questions": [{"question": "Keep activity history older than 2 years?", "owner": "VP Marketing", "needed_by": "2026-02-01"}]
}
```

Any key can be left out. If `checklist` is missing, the script fills in the standard cutover checklist from `references/cutover-checklist.md`.

## Don'ts

- Don't promise that history moves. Activity timelines, email engagement and attribution touchpoints often can't be imported as native records. Say what's possible for this pair of systems, and give the fallback (custom object, notes, or an archive export).
- Don't map to a target field that doesn't exist yet without marking it "create."
