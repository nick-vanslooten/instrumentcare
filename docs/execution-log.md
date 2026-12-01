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

### Open items for Nick
1. Deploy the Apps Script web app (see `apps-script/SETUP.md`) and send back the `/exec` URL.
2. Choose the customer-facing email (reply-to/contact) and, later, a domain.
3. Create a free GA4 property or GoatCounter site and send the ID.
4. Review the DRAFT policy sections (cancellation fee, redo window, damage claims).
5. Approve going public (indexable) and the $300 ad test.
6. Confirm Utah sales-tax treatment before taking payment.
