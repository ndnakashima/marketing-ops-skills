# Standard object correspondences

Starting points only: confirm against both systems' current documentation and the customer's actual setup (custom objects, renamed labels).

| Concept | HubSpot | Salesforce | Marketo | Account Engagement (Pardot) |
|---|---|---|---|---|
| Person | Contact | Lead and Contact (two objects) | Person (Lead) | Prospect |
| Organization | Company | Account | Company (synced from CRM) | Synced from Salesforce Account |
| Revenue record | Deal | Opportunity | Opportunity (synced, read-only) | Synced Opportunity |
| Initiative | Campaign | Campaign (+ Campaign Member) | Program (+ program status) | Campaign / Salesforce Campaign |
| Static group | Static list | Campaign members / report | Static list | Static list |
| Dynamic group | Active list / segment | Report | Smart list | Dynamic list |
| Lifecycle | Lifecycle stage + lead status | Lead Status, Opp Stage | Revenue Cycle Model stages | Prospect lifecycle |
| Score | HubSpot score properties | Custom fields | Score fields (behavior/demographic) | Score and grade |
| Activities | Engagements (email, call, meeting, note, task) | Task and Event | Activity log | Prospect activities |

## Traps by direction

**Salesforce → HubSpot**
- Leads and Contacts collapse into HubSpot Contacts. Decide how to mark converted vs. unconverted (lifecycle stage plus a "Salesforce record type" property).
- Account hierarchies map to HubSpot parent/child company associations.
- Opportunity line items → HubSpot line items need products created first.
- Opportunity Contact Roles → deal-to-contact associations with association labels.

**HubSpot → Salesforce**
- Contacts have to be split into Leads vs Contacts, usually by lifecycle stage or deal association.
- HubSpot multi-checkbox properties → Salesforce multi-select picklists (semicolon-separated).

**Marketo → HubSpot**
- Program membership and program status (the attribution backbone) don't have a direct native equivalent; use HubSpot Campaigns plus a custom property or custom object for status history.
- Marketo smart campaigns → HubSpot workflows: rebuild them, don't migrate. Inventory what each one does first.
- Revenue Cycle Model stages → lifecycle stage + lead status; keep stage dates as custom date properties.
- Tokens (my.tokens) → HubSpot personalization tokens or snippets; nothing migrates automatically.

**Pardot → HubSpot**
- Score and grade become two properties. Pardot grade letters need a picklist.
- Engagement Studio programs → workflows, rebuilt.

**Any → any**
- Email engagement history (opens, clicks) usually can't be imported as native activity. Archive it, or import summary fields (last open date, total clicks).
- Unsubscribes and hard bounces must come over first, before any send. Import them as opted-out or suppressed, and confirm before the first send.
- Owner fields need a user map (source user → target user), including deactivated users.
- Record IDs: keep the source ID in a custom field on every migrated record.
