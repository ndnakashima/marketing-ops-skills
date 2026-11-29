# Workflow risk checklist

Flag only what applies. Rank: **High** (wrong data, wrong sends, or legal exposure), **Medium** (silent failure or drift), **Low** (hygiene).

## Enrollment
- [ ] Re-enrollment is on for a property that changes often, so records loop or get repeat emails. *High*
- [ ] Re-enrollment is off, but the process should run every time (renewals, re-engagement). *Medium*
- [ ] The trigger uses "is known" or "contains" where an exact match was meant. *Medium*
- [ ] No suppression list: customers, competitors, employees or unsubscribed contacts can enroll. *High*
- [ ] The trigger depends on a form or list that has been renamed, archived or deleted. *High*

## Logic
- [ ] A branch has no else path, or the else path does nothing on purpose but isn't labeled. *Medium*
- [ ] Branch conditions overlap, so the order of branches decides the outcome. *Medium*
- [ ] Delays assume a time zone, or business hours, that isn't set. *Low*
- [ ] Goal criteria are missing, so records stay enrolled after they've converted. *Medium*

## Writes
- [ ] It overwrites a field that people or other workflows also set (lifecycle stage, owner, lead status, source). *High*
- [ ] It clears a field without saying why. *Medium*
- [ ] It moves lifecycle stage backward, or sets it on contacts that are already customers. *High*
- [ ] Two workflows write the same field, so the last one to run wins. *High*
- [ ] It creates records (deals, tasks, tickets) with no dedupe check. *Medium*

## Sends
- [ ] A marketing email can reach unsubscribed or non-marketing contacts (transactional settings misused). *High*
- [ ] An internal notification goes to a person, not a team inbox or role, so it breaks when they leave. *Medium*
- [ ] Webhooks have no failure alerting. *Medium*
- [ ] Rotating owner assignment includes inactive users. *Medium*

## Ownership
- [ ] No named owner, or the owner has left. *Medium*
- [ ] The name doesn't say what it does ("Copy of Nurture v2 FINAL"). *Low*
- [ ] It's on but hasn't enrolled anyone in 90 days, or it's off with records stuck in a delay. *Low*
- [ ] No description in the platform's description field. *Low*
