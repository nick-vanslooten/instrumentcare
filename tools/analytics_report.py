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
print(f"{'date':10} {'visitors':>8} {'pageviews':>9} {'form_starts':>11} {'requests':>8}")
for i in range(days - 1, -1, -1):
    d = (today - datetime.timedelta(days=i)).strftime("%Y%m%d")
    print(f"{d:10} {get('uv_'+d):>8} {get('pv_'+d):>9} {get('ev_form_start_'+d):>11} {get('ev_generate_lead_'+d):>8}")
print("\nAll-time: visitors", get("uv_all"), "| pageviews", get("pv_all"), "| requests", get("ev_generate_lead"),
      "| piano", get("ev_generate_lead_piano-tuning"), "| bow", get("ev_generate_lead_violin-bow-rehair"))
pages = ["home", "piano-tuning-utah-county", "violin-bow-rehair-utah-county", "request", "faq", "policies", "contact", "request-received"]
print("Pageviews by page:", {p: get("pv_" + p) for p in pages})
srcs = ["direct", "google", "google-ads", "facebook", "nextdoor", "teacher", "orchestra", "ref-google.com", "ref-facebook.com", "ref-m.facebook.com", "ref-l.facebook.com", "ref-nextdoor.com", "ref-bing.com"]
print("First-visit source (uvsrc_):", {s: v for s in srcs if (v := get("uvsrc_" + s))})
print("Requests by source (lead_src_):", {s: v for s in srcs if (v := get("lead_src_" + s))})
print("Note: counters are approximate; the Bookings sheet is the source of truth for requests.")
