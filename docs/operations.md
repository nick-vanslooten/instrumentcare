# InstrumentCare — Operations

## How a request flows (live since 2026-11-30)
1. Customer submits the form on the site (booking or contact).
2. The browser generates a Request ID (`IC-YYMMDD-XXXX`) and POSTs to **FormSubmit** (free, no account;
   endpoint `https://formsubmit.co/ajax/3600dd887abc7ac45f3e0a094363850f`, activated for
   `nicholas.vanslooten+instrumentcare@gmail.com`).
3. FormSubmit emails the request to **nicholas.vanslooten+instrumentcare@gmail.com** (subject
   `InstrumentCare booking IC-…`), Reply-To = customer. The email includes a `payload_json` field with every value.
   ⚠️ Gmail sometimes files these under **Spam**. Always search with spam included, and add a Gmail filter
   (`from:submissions@formsubmit.co` → Never send to Spam, label InstrumentCare) when someone is in the Gmail UI.
4. **Sync routine** (assistant, via Gmail + Google Sheets connectors) copies new requests into the
   **InstrumentCare Bookings** sheet and sends the customer confirmation email. See below.
5. Ops: work the request through the Status Key (New → Matching → Offered → Confirmed → Fulfilled).
   **No payment until Status = Confirmed and the customer accepted.**

## Sync routine (recommended: every 2 hours, 7am–10pm MT)
1. Gmail search (includeSpamTrash: true): `from:submissions@formsubmit.co to:nicholas.vanslooten+instrumentcare@gmail.com newer_than:3d`
2. Read column B (Request ID) of the Bookings tab → existing IDs.
3. `read_email` each hit; save as a JSON list; run `python3 tools/sync_formsubmit.py emails.json ids.txt`.
4. `append_rows` the returned rows to **Bookings**.
5. For each returned email where `test` is false: send it from Gmail (nicholas.vanslooten@gmail.com) to the customer,
   then set "Customer email sent" to `yes` (it is written as `pending`). TEST rows: don't email the fake address.
6. If a message was in Spam, `unmark_email_spam` it.
7. New non-TEST booking → notify Nick (it's already in his inbox; the routine can post a short summary).

## Customer emails
- Confirmation emails are sent from Nick's Gmail (nicholas.vanslooten@gmail.com); Gmail won't send *from* the
  `+instrumentcare` tag without a verified alias, but replies land in the same inbox.
- Public contact address: nicholas.vanslooten+instrumentcare@gmail.com (shown on /contact/, assembled in JS).

## Analytics
- Abacus counters (free, no account, no cookies): namespace `instrumentcare-nvs`.
  `python3 tools/analytics_report.py 7` prints visitors, page views, form starts and requests per day,
  first-visit source, and requests by source. Rate limit 30 hits / 10 s per visitor IP; normal browsing stays far below it.
- Exclude your own browser: open any page with `?ic_internal=1`.
- Upgrade path (needs a browser sign-up): GoatCounter (https://www.goatcounter.com/signup) or GA4 —
  put the code/ID in `config/site.json` → `analytics`, rebuild, push. Both run alongside Abacus.

## Optional upgrade: Google Apps Script backend
`apps-script/Code.gs` writes the sheet and sends both emails instantly with no sync routine, but must be
deployed from Nick's Google account in a browser (see `apps-script/SETUP.md`). Then set
`form_backend: "apps_script"` and `form_endpoint: <exec URL>` in `config/site.json`.

## Changing prices or policy numbers
`config/site.json` → `services.*.price`, `policy.late_cancel_fee_piano`, `policy.late_cancel_hours`, `policy.redo_days`;
then `python3 tools/build.py`, commit, push. Update `tools/sync_formsubmit.py` text if wording changes.
