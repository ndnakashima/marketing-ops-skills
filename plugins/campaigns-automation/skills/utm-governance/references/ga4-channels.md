# GA4 default channel rules (summary)

A working summary of how GA4's default channel group uses `utm_source` and `utm_medium`. Google updates these rules; confirm against the Analytics Help article "[GA4] Default channel group" before treating any rule as final.

| Channel | Rough rule | Safe medium values |
|---|---|---|
| Email | source or medium is `email`, `e-mail`, `e_mail` or `e mail` | `email` |
| Paid Search | source is a known search engine and medium matches `cpc`, `ppc`, `retargeting` or starts with `paid` (or an ads click ID) | `cpc` |
| Paid Social | source is a known social site and medium matches `cpc`, `ppc`, `retargeting` or starts with `paid` | `paid-social`, `cpc` |
| Paid Shopping | shopping source or campaign name containing "shop/shopping", with a paid medium | `cpc` |
| Paid Video | video source (youtube etc.) with a paid medium | `cpc`, `paid-video` |
| Display | medium is `display`, `banner`, `expandable`, `interstitial` or `cpm` | `display` |
| Paid Other | paid medium with a source that doesn't match the above | – |
| Organic Social | known social source, or medium `social`, `social-network`, `social-media`, `sm`, `social network`, `social media` | `social` |
| Organic Video | video source, or medium containing `video` | `video` |
| Organic Search | known search engine source with medium `organic` | `organic` |
| Referral | medium `referral`, `app` or `link` | `referral` |
| Affiliates | medium `affiliate` | `affiliate` |
| Audio | medium `audio` | `audio` |
| SMS | source or medium `sms` | `sms` |
| Mobile Push Notifications | medium ends with `push` or contains `mobile`/`notification` | `push` |
| Cross-network | campaign name contains "cross-network" (Google Ads Performance Max, Demand Gen) | – |
| Direct | source `(direct)` and medium `(none)` or `(not set)` | – |
| Unassigned | anything that matches no rule | avoid |

Case: Google states that channel definitions aren't case sensitive, so `Email` still lands in the Email channel. But source, medium and campaign values are stored as sent, so `Email` and `email` show up as separate rows in source/medium and campaign reports. Lowercase everything anyway.

Practical upshot: lock `utm_medium` to a short list (`email`, `cpc`, `paid-social`, `display`, `social`, `referral`, `affiliate`, `sms`, `qr`→ use `referral` or a custom channel group), and use lowercase everywhere. A medium like `newsletter`, `linkedin` or `Email_Blast` falls through to Unassigned.

Note: `paid-social` depends on the source also being recognized as a social site. If the source is unusual, `cpc` with a social source is the more reliable pairing.
