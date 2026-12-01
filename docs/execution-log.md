# InstrumentCare — Execution Log

Times are America/Denver (MST).

## 2026-11-30
- **Phase 1 research done** (outside this repo): 24 piano tuners and 16 string shops catalogued with published prices
  in the "InstrumentCare Provider Database" Google Sheet. Utah County piano tuning median published price ≈ $160
  (range $100–$300). No local shop publishes a bow-rehair price. $129 / $69 hypotheses look unprofitable after paid-search CAC.
- **Decision (Nick):** collect booking requests *before* contacting providers (demand-first).
- **Test prices set:** piano tuning $149 (pitch raise quoted before visit), violin bow rehair $89 (viola/cello quoted).
- **Built:** static site (home, two SEO landing pages with schema.org Service markup, request form, confirmation,
  FAQ, policies with DRAFT refund/redo/damage terms, contact). Price/config in `config/site.json`.
- **Backend:** `apps-script/Code.gs` (Sheet append + owner alert + customer confirmation). Tested offline with
  mocked Google services and an end-to-end headless-browser submission; a TEST row was written to the Bookings sheet.
- **Hosting:** GitHub Pages, `noindex` + `robots.txt` disallow until Nick approves going public.
- **No money spent. No providers contacted. No payments accepted.**

### Open items for Nick (superseded below)
1. Deploy the Apps Script web app (see `apps-script/SETUP.md`) and send back the `/exec` URL.
2. Choose the customer-facing email (reply-to/contact) and, later, a domain.
3. Create a free GA4 property or GoatCounter site and send the ID.
4. Review the DRAFT policy sections (cancellation fee, redo window, damage claims).
5. Approve going public (indexable) and the $300 ad test.
6. Confirm Utah sales-tax treatment before taking payment.

## 2026-11-30 (late), Nick: "take care of all of this except going public"
- **Backend wired (no Nick login needed):** form → FormSubmit (free, no account) → email to
  nicholas.vanslooten+instrumentcare@gmail.com → assistant sync into the Bookings sheet + customer confirmation email.
  Activated FormSubmit through the link it emailed to that inbox. Apps Script stays an optional upgrade (needs Nick's browser OAuth).
- **Live TEST passed:** IC-261130-CJZM was submitted on the live site, arrived in Gmail (filed under Spam, so I moved it back to the inbox),
  was synced to the sheet as Status TEST, and a TEST confirmation email went to the InstrumentCare inbox.
- **Contact email:** nicholas.vanslooten+instrumentcare@gmail.com. Free, and already readable via the Gmail connector. The bot's own
  inbox is turned off. The Ravello and exec-sec accounts belong to other roles, so I didn't use them.
- **Analytics:** Abacus counters, free with no account. They count page views, first-time visitors and source, form starts and requests.
  GoatCounter or GA4 would need a browser sign-up. Test traffic from 11/30 is in the counters: 1 visitor, about 7–15 page views, 1 request.

### Policy decisions (defaults set by the assistant. Nick can revise any of them in config/site.json or tools/build.py)
| Topic | Decision |
|---|---|
| Payment | No charge until a technician and time are confirmed **and** the customer accepts |
| Cancel before confirmation | Always free |
| Cancel after confirmation | Free up to 24 h before; full refund |
| Piano late cancel (<24 h) / no-show / no access | **$35** trip fee |
| Bow drop-off cancellation | No fee |
| Technician cancels | Customer picks full refund or new time |
| Redo | Report within **7 days** → same technician corrects at no cost; refund the service if a redo can't be arranged |
| Damage | Handled by the technician's business and its insurance (if any); InstrumentCare coordinates and states it is not the service provider and does not insure instruments; refund of the amount paid to InstrumentCare if work wasn't performed as described |
| Exclusions | Normal wear, pre-existing conditions, age/condition issues (e.g. old strings breaking) |
| Privacy | Data used only for the request, shared with the matched technician, not sold; names the processor types (form service, email, Sheets, cookieless counters) |

### Open questions
- **Sales tax:** the site makes no claim either way. Need to confirm how Utah sales tax applies to tuning and rehair, and whether InstrumentCare has marketplace-facilitator obligations, before taking payment.
- Payment method for confirmed bookings (e.g. Stripe payment link after acceptance). Not set up yet.
- A sync routine must be scheduled (docs/operations.md) so requests reach the sheet and customers get confirmations.
- Gmail filter to keep FormSubmit mail out of Spam. Needs the Gmail web UI (no connector tool for filters).
- Going public, a domain, and the $300 ad test are Nick's call.

## 2026-11-30 23:55 MT: Site made public (Nick approved, "make the site public")
- `config/site.json` → `indexable: true`, rebuilt, pushed. Every page now has `robots: index,follow` (the confirmation page `/request-received/` stays `noindex,follow`). The preview banner is gone.
- `robots.txt` now allows everything and points to `sitemap.xml`. The sitemap lists 7 pages with lastmod dates. Crawlers only read robots.txt at the host root (`nick-vanslooten.github.io/robots.txt`, which returns 404 = allow all), so the project-level file is informational. Submit the sitemap in Search Console.
- Not done (needs accounts or approval): custom domain, Google Search Console verification + sitemap submission, Google Business Profile (service-area business), Bing Webmaster Tools, $300 ads test.
