# Default cutover checklist

| Phase | Task |
|---|---|
| Before | Freeze new fields, picklist values and workflows in the source system |
| Before | Export a full backup of every object being moved, plus a field and picklist export |
| Before | Build the user/owner map, including deactivated users |
| Before | Create target fields and picklist values; store the source record ID on every object |
| Before | Import suppression first: unsubscribes, hard bounces, do-not-contact |
| Before | Pilot import of 500 to 1,000 records; reconcile counts and spot-check 25 records by hand |
| Before | Rebuild critical automations (routing, lifecycle, alerts) and test them with pilot records |
| Before | Sign off on the mapping workbook with each field owner |
| Cutover | Pause source automations and syncs (forms, integrations, scheduled sends) |
| Cutover | Final delta export since the full backup; import in object order (companies → contacts → deals → activities) |
| Cutover | Re-associate records (contact ↔ company ↔ deal) and verify association counts |
| Cutover | Repoint forms, tracking code, integrations and webhooks to the target |
| Cutover | Reconcile record counts per object against the source; log any gaps |
| After | Monitor routing, lead assignment and alerts daily for two weeks |
| After | Compare key reports (pipeline, MQLs, email volume) against the source baseline |
| After | Keep the source read-only for an agreed period, then archive exports and close it |
| After | Document what changed and where things live now |
