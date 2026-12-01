# Connect the booking form to Google Sheets + email (one-time, ~5 minutes, free)

The website is static (GitHub Pages). Submissions go to a **Google Apps Script web app** bound to the
**InstrumentCare Bookings** Google Sheet. Apps Script is free and runs under Nick's Google account, so it
must be deployed by Nick (it needs his OAuth consent; an assistant can't grant it).

Sheet: https://docs.google.com/spreadsheets/d/1AVT3sbv7tZXt8tvS04IlIRDSbuf7f0ElKlmzXawsaUI/edit

## Steps
1. Open the sheet → **Extensions → Apps Script**.
2. Delete the placeholder code, paste the whole contents of [`Code.gs`](Code.gs), click **Save**.
3. (Optional) **Project Settings → Script properties**: add
   - `NOTIFY_EMAIL` — where new-request alerts go (default: your Google account)
   - `REPLY_TO` — reply-to on customer emails (e.g. a future hello@ address)
   - `SITE_URL` — `https://nick-vanslooten.github.io/instrumentcare`
4. Select the function **`selfTest`** → **Run** → approve the permissions prompt
   ("Google hasn't verified this app" → Advanced → Go to project — it's your own script).
   A TEST row appears in *Bookings* and you get two emails (alert + customer copy).
5. **Deploy → New deployment → type: Web app**
   - Execute as: **Me**
   - Who has access: **Anyone**
   → **Deploy** → copy the **Web app URL** (ends in `/exec`).
6. Send that URL to the assistant (or paste it into `config/site.json` → `form_endpoint`, run
   `python3 tools/build.py`, commit and push). The URL is not a secret — it is visible in page source by design.

## Notes
- Customer confirmations are sent by MailApp from the deploying Google account, with sender name
  "InstrumentCare". Free quota: ~100 emails/day on a consumer Gmail account.
- To change the code later: edit, then **Deploy → Manage deployments → Edit → Version: New version** (the URL stays the same).
- Spam: a hidden honeypot field drops simple bots. If spam appears, add a Turnstile/reCAPTCHA later.
- Rows whose name or notes contain the word `TEST` get Status `TEST` — exclude them from metrics.
