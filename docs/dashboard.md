# InstrumentCare — Weekly Dashboard

Source of truth for orders: **InstrumentCare Bookings** sheet (exclude Status = `TEST`).
Week = Mon–Sun, America/Denver. Channels tracked separately via `utm_source` / `utm_medium` / "Heard about us".

## Status (as of 2026-11-30)
| Item | State |
|---|---|
| Website | **Public** on GitHub Pages (indexable since 2026-11-30) |
| Booking backend (Sheet + emails) | **Live**: FormSubmit → Gmail → sync routine → Bookings sheet + customer confirmation |
| Analytics | **Live**: Abacus counters (`tools/analytics_report.py`); GoatCounter/GA4 optional |
| Participating providers | 0 confirmed (outreach not started, by decision: demand first) |
| Ad spend | $0 of $300 (not approved yet) |
| Prices live on site | Piano tuning $149 · Violin bow rehair $89 (test prices) |
| Policies | Final defaults published (no DRAFT); see execution log for the decision table |
| Contact email | nicholas.vanslooten+instrumentcare@gmail.com |

## Validation targets
| Target | Goal | Current |
|---|---|---|
| Paid customers | 10 | 0 |
| Participating providers | 3 | 0 |
| Successful fulfillment | ≥ 90% | – |
| Contribution margin after ads | > $0 / order | – |
| Repeat / referral evidence | any | – |

## Weekly metrics
| Metric | Definition | Wk 1 | Wk 2 | Wk 3 | Wk 4 |
|---|---|---|---|---|---|
| Website visitors | Unique visitors (analytics) | | | | |
| Cost per visitor | Ad spend ÷ paid-channel visitors | | | | |
| Booking requests | Non-TEST booking rows | | | | |
| Booking conversion rate | Requests ÷ visitors | | | | |
| Paid bookings | Payment status = paid | | | | |
| Fulfilled bookings | Status = Fulfilled | | | | |
| Customer acquisition cost | Ad spend ÷ paid bookings (by channel) | | | | |
| Average transaction value | Customer revenue ÷ paid bookings | | | | |
| Technician payout | Total + per job | | | | |
| Gross spread | Revenue − tech payout | | | | |
| Contribution margin | Spread − processing − ads − refunds − support − logistics | | | | |
| Cancellation / refund rate | (Cancelled + Refunded) ÷ confirmed | | | | |
| Fulfillment success rate | Fulfilled ÷ confirmed | | | | |
| Customer satisfaction | Avg rating (1–5), # responses | | | | |
| Provider willingness to continue | Providers who'd take more jobs ÷ providers used | | | | |
| Unserviceable requests | Requests we couldn't match (demand signal) | | | | |

## By channel
| Channel | Spend | Visitors | Requests | Paid | Fulfilled | CAC | Contribution |
|---|---|---|---|---|---|---|---|
| Google Ads — piano | | | | | | | |
| Google Ads — bow | | | | | | | |
| Local SEO / organic | | | | | | | |
| Teachers / orchestras | | | | | | | |
| Music schools | | | | | | | |
| Referrals | | | | | | | |
| Direct / other | | | | | | | |
