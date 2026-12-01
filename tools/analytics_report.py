#!/usr/bin/env python3
"""Print InstrumentCare traffic + conversion counters from Abacus (free, no account).
Usage: python3 tools/analytics_report.py [days=7]"""
import json, sys, urllib.request, datetime
from pathlib import Path
NS = json.loads((Path(__file__).resolve().parent.parent / "config/site.json").read_text())["analytics"]["abacus_namespace"]
def get(k):
    try:
        with urllib.request.urlopen(f"https://abacus.jasoncameron.dev/get/{NS}/{k}", timeout=10) as r:
            return json.load(r).get("value", 0)
    except Exception:
        return 0
days = int(sys.argv[1]) if len(sys.argv) > 1 else 7
today = datetime.date.today()
tot = {"uv": 0, "pv": 0, "fs": 0, "lead": 0}
print(f"{'date':10} {'visitors':>8} {'pageviews':>9} {'form_starts':>11} {'requests':>8}")
for i in range(days - 1, -1, -1):
    d = (today - datetime.timedelta(days=i)).strftime("%Y%m%d")
    row = {"uv": get('uv_'+d), "pv": get('pv_'+d), "fs": get('ev_form_start_'+d), "lead": get('ev_generate_lead_'+d)}
    for k in tot: tot[k] += row[k]
    print(f"{d:10} {row['uv']:>8} {row['pv']:>9} {row['fs']:>11} {row['lead']:>8}")
print(f"{'total':10} {tot['uv']:>8} {tot['pv']:>9} {tot['fs']:>11} {tot['lead']:>8}")
print("All-time requests by service: piano", get("ev_generate_lead_piano-tuning"), "| bow", get("ev_generate_lead_violin-bow-rehair"))
pages = ["home", "piano-tuning-utah-county", "violin-bow-rehair-utah-county", "request", "faq", "policies", "contact", "request-received"]
print("Pageviews by page:", {p: get("pv_" + p) for p in pages})
srcs = ["direct", "google", "google-ads", "facebook", "nextdoor", "teacher", "orchestra", "ref-google.com", "ref-facebook.com", "ref-m.facebook.com", "ref-l.facebook.com", "ref-nextdoor.com", "ref-bing.com"]
print("First-visit source (uvsrc_):", {s: v for s in srcs if (v := get("uvsrc_" + s))})
print("Requests by source (lead_src_):", {s: v for s in srcs if (v := get("lead_src_" + s))})
print("Note: counters are approximate; the Bookings sheet is the source of truth for requests.")
