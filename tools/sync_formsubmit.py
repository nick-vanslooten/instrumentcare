#!/usr/bin/env python3
"""Turn FormSubmit notification emails into Bookings-sheet rows + customer confirmation emails.

Used by the sync routine (see docs/operations.md):
  1. Search Gmail (includeSpamTrash) for: from:submissions@formsubmit.co to:nicholas.vanslooten+instrumentcare@gmail.com
  2. read_email each hit; save the JSON results as a list to a file.
  3. python3 tools/sync_formsubmit.py emails.json [existing_ids.txt]  -> prints {"rows": [...], "emails": [...]}
  4. Append "rows" to Bookings (append_rows); send each "emails" item from Gmail; skip ids already in the sheet.
Column order matches apps-script/Code.gs COLUMNS so both backends write identical rows."""
import json, re, sys, datetime
COLUMNS = ["Received (MT)","Request ID","Status","Type","Service","Price quoted","ZIP","Coverage","Name","Email","Phone",
  "Instrument details","Window 1","Window 2","Window 3","Customer notes","Heard about us","utm_source","utm_medium",
  "utm_campaign","utm_term","utm_content","gclid","First referrer","First landing page","Submit page","Client ID","Test?",
  "Customer email sent","Assigned technician","Tech payout","Confirmed time","Final price","Payment status","Fulfilled date",
  "Customer rating (1-5)","Internal notes"]
KEY = {"Type":"type","Service":"service_name","Price quoted":"price_quoted","ZIP":"zip","Coverage":"coverage","Name":"name",
  "Email":"email","Phone":"phone","Instrument details":"instrument_details","Window 1":"window_1","Window 2":"window_2",
  "Window 3":"window_3","Customer notes":"notes","Heard about us":"heard","utm_source":"utm_source","utm_medium":"utm_medium",
  "utm_campaign":"utm_campaign","utm_term":"utm_term","utm_content":"utm_content","gclid":"gclid","First referrer":"first_referrer",
  "First landing page":"first_landing_page","Submit page":"submit_page","Client ID":"client_id","Request ID":"request_id"}
CONFIRM_WITHIN = "1–2 business days"
SITE = "https://nick-vanslooten.github.io/instrumentcare"

def payload(body):
    m = re.search(r"payload_json\s+(\{.*?\})\s*\r?\n", body, re.S)
    return json.loads(m.group(1)) if m else None

def mt(iso):
    d = datetime.datetime.fromisoformat(iso.replace("Z", "+00:00"))
    return (d - datetime.timedelta(hours=7)).strftime("%Y-%m-%d %H:%M:%S")  # MST (Utah has no DST change until March)

def is_test(p):
    return bool(re.search(r"\bTEST\b", p.get("name", "") + " " + p.get("notes", "")))

def safe(v):
    v = "" if v is None else str(v)
    return "'" + v if v and v[0] in "=+-@" else v

def confirmation(p):
    first = (p.get("name") or "there").split()[0]
    if p.get("type") == "contact":
        body = f"Hi {first},\n\nThanks for contacting InstrumentCare. We received your message (ref {p['request_id']}) and will reply within {CONFIRM_WITHIN}.\n\n— InstrumentCare"
        subj = f"InstrumentCare: we received your message ({p['request_id']})"
    else:
        wins = "\n".join(f"  {i}. {w}" for i, w in enumerate([p.get('window_1'), p.get('window_2'), p.get('window_3')], 1) if w)
        body = (f"Hi {first},\n\nThanks for your InstrumentCare request. Here is what we received (reference {p['request_id']}):\n\n"
                f"Service: {p.get('service_name')}\nPrice: {p.get('price_quoted')} (not charged)\n"
                + (f"  {p['price_detail']}\n" if p.get("price_detail") else "")
                + f"ZIP: {p.get('zip')}\nPreferred times:\n{wins}\n\n"
                f"What happens next:\n"
                f"1. Within {CONFIRM_WITHIN} we'll contact you with an independent local technician, a confirmed time and the final price, or let you know if we can't cover your request.\n"
                f"2. Nothing has been charged. You're only charged after you accept the confirmed booking.\n"
                f"3. Need to change or cancel? Just reply to this email. Cancelling before confirmation is always free.\n\n"
                f"Services are performed by independent technicians; InstrumentCare coordinates booking and customer support.\n"
                f"Policies: {SITE}/policies/\n\n— InstrumentCare")
        subj = f"InstrumentCare: we received your request ({p['request_id']})"
    return {"to": p["email"], "subject": subj, "body": body, "request_id": p["request_id"], "test": is_test(p)}

def main():
    emails = json.load(open(sys.argv[1]))
    seen = set(open(sys.argv[2]).read().split()) if len(sys.argv) > 2 else set()
    rows, outs, skipped = [], [], []
    for e in emails:
        p = payload(e.get("body", ""))
        if not p or not p.get("request_id"):
            skipped.append(e.get("id")); continue
        if p["request_id"] in seen:
            continue
        seen.add(p["request_id"])
        t = is_test(p)
        special = {"Received (MT)": mt(e["date"]), "Status": "TEST" if t else "New", "Test?": "TEST" if t else "",
                   "Customer email sent": "pending", "Internal notes": f"via FormSubmit email {e.get('id')}"}
        rows.append([safe(special[c]) if c in special else safe(p.get(KEY.get(c, ""), "")) if c in KEY else "" for c in COLUMNS])
        outs.append(confirmation(p))
    print(json.dumps({"rows": rows, "emails": outs, "skipped_no_payload": skipped}, ensure_ascii=False, indent=1))

if __name__ == "__main__":
    main()
