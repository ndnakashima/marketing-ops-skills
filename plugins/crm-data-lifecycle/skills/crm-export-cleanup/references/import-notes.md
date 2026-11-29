# Import notes by system

Check these in the target system before importing. Field names and options vary by account and change over time, so treat this as a checklist, not a spec.

## HubSpot
- Email is the unique key for contacts. Importing a file with an existing email updates that contact instead of creating a new one.
- Country and State/Region are free-text properties by default. If the portal made them dropdowns, values have to match the option labels or internal values exactly.
- Lifecycle stage can only move forward on import unless the property is cleared first.
- Choose "Create and update contacts" vs "Create only" deliberately. Map unknown columns to "Don't import" rather than creating new properties by accident.
- Marketing contact status: decide whether imported contacts should be set as marketing contacts, since that affects billing.

## Salesforce
- Duplicate and matching rules decide what happens to dupes. The Data Import Wizard can match leads and contacts on email; Data Loader can't match on email unless you map Salesforce IDs or use an external ID.
- With State and Country picklists turned on, values have to match the configured picklist (ISO codes or full names, depending on setup).
- Leads and contacts are separate objects. Settle which one the file belongs in before mapping.

## Marketo
- Dedupes on email by default (other keys need custom dedupe rules).
- Imports go to a static list; choose the lead source and acquisition program on purpose so attribution isn't lost.
- Country and State values feed segmentations and smart lists, so standardize them before import, not after.

## Any ESP
- Only import people with a documented opt-in. The cleanup doesn't establish consent.
- Keep role-based addresses out of cold sends; they draw more complaints and some ESPs block them.
- Never import disposable-domain addresses into a sending list.
