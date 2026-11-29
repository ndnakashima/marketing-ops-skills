# Email Preflight checks

What each check looks for and why it matters. Severity: **Fail** blocks the send, **Warn** should be fixed, **Note** is context.

| Area | Check | Severity | Why it matters |
|---|---|---|---|
| Size | HTML over ~102 KB | Fail | Gmail clips the message. The footer and unsubscribe link are usually what gets hidden. |
| Size | HTML over ~85 KB | Warn | ESP click tracking rewrites every link and adds bytes at send time. |
| Rendering | script, form, iframe, video, embed, object, external CSS | Warn | Stripped or ignored by Gmail and Outlook. |
| Images | img with no alt attribute | Fail | Outlook blocks images by default, and screen readers say nothing or read the file name. |
| Images | alt="" | Note | Correct for decorative images only. |
| Images | No width attribute | Warn | Outlook for Windows (Word rendering engine) ignores CSS widths. |
| Images | http:// or data: src | Warn | Insecure images may be blocked; base64 images are blocked by Gmail and most Outlooks. |
| Images | Under 300 characters of live text | Warn | Image-only emails go blank with images off and score badly with filters. |
| Links | Empty, # or javascript: href | Fail | Dead calls to action. |
| Links | http:// links | Warn | Browser warnings, and some security gateways flag them. |
| Links | Public shorteners (bit.ly etc.) | Warn | Heavily used by spammers, so filters penalize them. |
| Accessibility | "Click here" style link text | Warn | Screen reader users navigate by link list. |
| Tracking | Content links missing utm_source / medium / campaign | Warn | Traffic shows up as direct or referral in analytics. |
| Tracking | More than one utm_campaign value | Warn | One send gets split across report rows. |
| Tracking | Capitals or spaces in UTM values | Warn | GA4 is case-sensitive: "Email" and "email" are two values. |
| Compliance | No unsubscribe / preferences link | Fail | Expected by CAN-SPAM, CASL, GDPR and mailbox providers. |
| Compliance | List-Unsubscribe and List-Unsubscribe-Post headers | Fail | Required by Gmail and Yahoo for bulk senders since 2024 (RFC 8058 one-click). |
| Compliance | Postal address | Warn | CAN-SPAM requires a valid physical postal address. |
| Accessibility | No lang on html, no title | Warn | Screen readers pick voice and pronunciation from lang. |
| Accessibility | Tables without role="presentation" | Warn | Layout tables get read aloud as data tables. |
| Accessibility | Font size under 14px | Warn | Hard to read on phones; iOS Mail auto-scales under 13px. |
| Mobile | No viewport meta; elements over 640px wide | Warn | Sideways scrolling and shrunken text on phones. |
| Dark mode | No color-scheme meta or prefers-color-scheme CSS | Warn | Clients invert colors unpredictably; dark logos vanish. |
| Content | No hidden preheader, or one outside 40–140 characters | Warn | The inbox preview shows "View in browser" or alt text instead. |
| Content | Merge tags without fallbacks | Warn | Blank fields produce "Hi ,". |
| Content | Lorem ipsum, TODO, TBD, TK, [insert…] | Fail | Embarrassing, and common. |
| Subject | Over 60 characters, all caps, !!!, spam wording | Warn | Truncation on mobile and filter scoring. |
