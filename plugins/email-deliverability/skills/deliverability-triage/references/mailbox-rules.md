# Mailbox provider sender requirements (summary)

Summarized from Google, Yahoo and Microsoft's published sender guidelines. Providers update these; confirm against the current pages before quoting them as final: Google "Email sender guidelines" (support.google.com/a/answer/81126), Yahoo Sender Hub (senders.yahooinc.com), and Microsoft's Outlook.com sender requirements.

## All senders (Gmail)
- SPF or DKIM authentication
- Valid forward and reverse DNS (PTR) for sending IPs
- TLS for transmission
- Spam rate in Postmaster Tools kept below 0.10%, and never reaching 0.30%
- Messages formatted per RFC 5322; don't impersonate Gmail From headers

## Bulk senders (Gmail: about 5,000+ messages a day to personal Gmail accounts; Yahoo has similar rules)
- **Both** SPF and DKIM
- DMARC record published, at least `p=none`
- DMARC alignment: the From domain aligns with the SPF or the DKIM domain
- One-click unsubscribe for marketing and subscribed messages: `List-Unsubscribe` and `List-Unsubscribe-Post: List-Unsubscribe=One-Click` headers (RFC 8058), plus a visible unsubscribe link in the body
- Unsubscribe requests honored within 2 days
- Spam rate below 0.30%
- Once a sender is classed as bulk, Gmail keeps treating it as bulk

## Microsoft (Outlook.com, Hotmail, Live)
- From May 2025, high-volume senders (5,000+ a day) are expected to pass SPF, DKIM and DMARC (at least `p=none`, aligned with SPF or DKIM), and to offer working unsubscribe links and hygiene practices. Non-compliant mail may be junked or rejected.

## Thresholds to watch
| Metric | Healthy | Act now |
|---|---|---|
| Spam complaint rate (Postmaster Tools) | < 0.10% | ≥ 0.30% |
| Hard bounce rate per send | < 1% | > 2% |
| Domain reputation (Postmaster) | High / Medium | Low / Bad |
