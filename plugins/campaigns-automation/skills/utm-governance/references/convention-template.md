# UTM convention: [Company]

Owner: [name, team] · Last updated: [date] · Questions: [channel]

## The five rules
1. Lowercase only. No spaces: use hyphens inside values.
2. `utm_medium` comes only from the list below. New mediums need the owner's approval.
3. `utm_source` comes from the allowed list; add new ones in this doc first.
4. `utm_campaign` follows the pattern exactly.
5. No personal data in any UTM, ever.

## utm_medium (closed list)
| Value | Use for | GA4 channel |
|---|---|---|
| email | All marketing and lifecycle email | Email |
| cpc | Paid search, and paid social where the source isn't recognized | Paid Search / Paid Social |
| paid-social | Paid placements on social networks | Paid Social |
| display | Programmatic and banner ads | Display |
| social | Organic social posts | Organic Social |
| referral | Partners, guest posts, QR codes on print | Referral |
| affiliate | Affiliate network links | Affiliates |
| sms | Text messages | SMS |

## utm_source (allowed list)
| Value | Platform |
|---|---|
| [hubspot / klaviyo / newsletter-name] | Email platform or named newsletter |
| google | Google Ads |
| linkedin | LinkedIn (organic and paid) |
| meta | Facebook and Instagram ads |
| [partner-name] | Named partners |

## utm_campaign pattern
`[yyyy-mm]_[program]_[short-name]`, for example `2026-03_webinar_routing-audit`.

## utm_content
Which creative or link: `hero-cta`, `footer-link`, `video-a`, `carousel-2`.

## utm_term
Paid keyword or audience name only.

## Examples
| Link | Final URL |
|---|---|
| March newsletter, main CTA | `https://example.com/guide?utm_source=newsletter-name&utm_medium=email&utm_campaign=2026-03_newsletter_march&utm_content=hero-cta` |

## How to request a new value
[Process: form, channel, or owner to ping.]
