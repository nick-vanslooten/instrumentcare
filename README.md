# InstrumentCare — demand-test website

Static, mobile-first site for a demand-first marketplace experiment: piano tuning and violin bow
rehairs in Utah County, Utah. Collects **booking requests only — no payment**. Requests go through FormSubmit (free) to Gmail and are
synced into a Google Sheet; see `docs/operations.md`. A Google Apps Script backend is included as an optional upgrade.

- **Live site:** https://nick-vanslooten.github.io/instrumentcare/ (public, indexable since 2026-11-30)
- **Bookings sheet:** https://docs.google.com/spreadsheets/d/1AVT3sbv7tZXt8tvS04IlIRDSbuf7f0ElKlmzXawsaUI/edit
- **Provider research** (not in this public repo): Google Sheet "InstrumentCare Provider Database".

## Layout
| Path | What |
|---|---|
| `config/site.json` | **The one place to change prices**, the form endpoint, analytics IDs, contact email and `indexable` |
| `tools/build.py` | Generates every page + `assets/js/config.js` from the config (Python 3, no deps) |
| `index.html`, `*/index.html` | Generated pages (committed so GitHub Pages can serve them) |
| `assets/` | CSS + JS (`site.js` form logic & UTM capture, `analytics.js` GA4/GoatCounter shim) |
| `apps-script/` | Backend `Code.gs` + `SETUP.md` (one-time deploy by Nick) |
| `tools/test_apps_script.js` | Offline test of the backend with mocked Google services (`node tools/test_apps_script.js`) |
| `docs/` | `dashboard.md` (weekly metrics), `execution-log.md`, `operations.md` (request flow, sync routine, analytics) |
| `tools/sync_formsubmit.py` | Turns FormSubmit emails into sheet rows + customer confirmation emails |
| `tools/analytics_report.py` | Prints traffic/conversion counters |

## Change a price
Edit `config/site.json` → `services.*.price`, run `python3 tools/build.py`, commit, push. Pages, schema.org
markup, the form's price box and the confirmation email all follow.

## Go public (needs Nick's approval)
Set `"indexable": true` (and `base_url` if a custom domain is added), rebuild, push. This switches
`robots` meta to index and `robots.txt` to allow + sitemap, and removes the preview banner.

## Rules
- No secrets in this repo. The Apps Script URL is public by design; nothing else is needed client-side.
- No fabricated reviews, testimonials, credentials, technician counts or availability.
