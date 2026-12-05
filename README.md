# Marketing Ops Skills for Claude

**12 free, open-source Claude skills for marketing operations**, by [Naomi D. Nakashima](https://helpmenaomi.com/). Browse them all on the [skills page](https://helpmenaomi.com/free-marketing-ops-claude-skills/).

Each skill does one job that marketing ops people do every week. Add one to Claude, and it switches on whenever you're doing that kind of work: pasting an email, uploading a contact export, planning a migration.

> **They read your data. They never send an email or change your CRM.**
> Scripts write new files next to your originals and nothing else.

```
Email and deliverability                                  4 skills
├── Email Preflight                                       Pre-send QA
├── Deliverability Triage                                 Spam diagnosis
├── List Sunset Policy                                    Who to stop mailing
└── Email Program Business Case                           Email ROI

CRM, data and lifecycle                                   4 skills
├── CRM Export Cleanup                                    List cleanup
├── Lifecycle Stage Designer                              Funnel stages
├── Lead Scoring Model Builder                            Scoring + back-test
└── CRM Migration Mapper                                  Migrations

Campaigns and automation                                  4 skills
├── Campaign Request → Build Spec                         Intake
├── Workflow Documenter                                   Documentation
├── UTM Governance                                        Tracking
└── MarTech Stack Audit                                   Stack review
```

## The skills

### Email and deliverability

| Skill | What it does | Download |
|---|---|---|
| **Email Preflight** | 30+ pre-send checks on email HTML: Gmail clipping, alt text, dead links, UTM consistency, one-click unsubscribe headers, dark mode, accessibility, leftover merge tags. | [zip](https://github.com/ndnakashima/marketing-ops-skills/releases/latest/download/email-preflight.zip) |
| **Deliverability Triage** | Works through authentication, bulk-sender rules, reputation, list and content, in that order, and returns a ranked fix plan. Uses the free Deliverability Check MCP server. | [zip](https://github.com/ndnakashima/marketing-ops-skills/releases/latest/download/deliverability-triage.zip) |
| **List Sunset Policy** | Sorts subscribers into engagement tiers (with Apple Mail Privacy Protection in mind), writes the sunset and re-engagement policy, and outputs import-ready segments. | [zip](https://github.com/ndnakashima/marketing-ops-skills/releases/latest/download/list-sunset-policy.zip) |
| **Email Program Business Case** | Benchmark-backed revenue ranges for flows and campaigns, with the math shown, written up as a one-page ask with payback. Uses the free Email Revenue Case MCP server. | [zip](https://github.com/ndnakashima/marketing-ops-skills/releases/latest/download/email-program-business-case.zip) |

### CRM, data and lifecycle

| Skill | What it does | Download |
|---|---|---|
| **CRM Export Cleanup** | Dedupes on email, standardizes countries, states, names and titles, flags role-based and disposable emails. Never deletes: every change is logged and questionable rows go to review. | [zip](https://github.com/ndnakashima/marketing-ops-skills/releases/latest/download/crm-export-cleanup.zip) |
| **Lifecycle Stage Designer** | Interviews you, then writes stage definitions with entry and exit rules, owners and SLAs, plus a build plan for HubSpot, Salesforce or Marketo. | [zip](https://github.com/ndnakashima/marketing-ops-skills/releases/latest/download/lifecycle-stage-designer.zip) |
| **Lead Scoring Model Builder** | Finds which attributes and behaviors actually predicted pipeline in your history, back-tests the model, and recommends an MQL threshold. | [zip](https://github.com/ndnakashima/marketing-ops-skills/releases/latest/download/lead-scoring-builder.zip) |
| **CRM Migration Mapper** | Builds the migration workbook: objects, fields, picklist translations, what to leave behind, a cutover checklist and open questions. | [zip](https://github.com/ndnakashima/marketing-ops-skills/releases/latest/download/crm-migration-mapper.zip) |

### Campaigns and automation

| Skill | What it does | Download |
|---|---|---|
| **Campaign Request → Build Spec** | Turns "we need a webinar push" into build items, suppression rules, UTMs, a timeline and a QA checklist. | [zip](https://github.com/ndnakashima/marketing-ops-skills/releases/latest/download/campaign-build-spec.zip) |
| **Workflow Documenter** | Turns a workflow (screenshot, export or description) into a one-page doc, checked against a 20-point risk list. | [zip](https://github.com/ndnakashima/marketing-ops-skills/releases/latest/download/workflow-documenter.zip) |
| **UTM Governance** | Designs a naming convention, builds links that follow it, and audits GA4 exports for case splits, near-duplicate sources and traffic landing in Unassigned. | [zip](https://github.com/ndnakashima/marketing-ops-skills/releases/latest/download/utm-governance.zip) |
| **MarTech Stack Audit** | Maps the stack from outside (live) and inside (what you tell it), then finds overlaps, orphaned tags, consent gaps and renewals to cut. Uses the free MarTech Stack Check MCP server. | [zip](https://github.com/ndnakashima/marketing-ops-skills/releases/latest/download/martech-stack-audit.zip) |

**All 12 in one download:** [all-marketing-ops-skills.zip](https://github.com/ndnakashima/marketing-ops-skills/releases/latest/download/all-marketing-ops-skills.zip) (contains the 12 zips; upload them one at a time).

## Install

### In the Claude app (claude.ai, desktop or mobile)
1. Download the skill's zip above. Don't unzip it.
2. In Claude, open **Plugins** in the sidebar, click **Add**, then **Upload**. Or go straight to [claude.ai/plugins/new/upload](https://claude.ai/plugins/new/upload).
3. Upload the zip and switch the skill on. It runs automatically when your request matches what it's for.

Skills need code execution turned on (**Settings › Capabilities**).

### In Claude Code
```
/plugin marketplace add ndnakashima/marketing-ops-skills
/plugin install email-deliverability@helpmenaomi-marketing-ops
/plugin install crm-data-lifecycle@helpmenaomi-marketing-ops
/plugin install campaigns-automation@helpmenaomi-marketing-ops
```
Each plugin installs one group of four skills.

## Free MCP servers that pair with these skills

Three skills get live data from free, read-only MCP servers. In Claude, open **Plugins**, click **Add**, add it as a custom connector, paste the URL, and leave sign-in off.

| Server | URL |
|---|---|
| Deliverability Check | `https://mcp.helpmenaomi.com/deliverability-check` |
| Email Revenue Case | `https://mcp.helpmenaomi.com/email-revenue-case` |
| MarTech Stack Check | `https://mcp.helpmenaomi.com/stack-check` |

More at [helpmenaomi.com/mcp-servers](https://helpmenaomi.com/mcp-servers/).

## What's inside a skill

```
email-preflight/
├── SKILL.md          instructions Claude follows
├── scripts/          Python helpers (standard library; the migration mapper also uses openpyxl)
└── references/       checklists, templates and rule summaries
```

Everything is plain text. Read any skill before you install it.

## Contributing

Found a bug, a rule that has changed, or a check that's missing? [Open an issue](https://github.com/ndnakashima/marketing-ops-skills/issues). Pull requests are welcome.

## License

[MIT](LICENSE) © 2026 Naomi D. Nakashima. Use them, adapt them, share them.
