#!/usr/bin/env python3
"""Static site generator for InstrumentCare.

All prices / endpoints / flags live in config/site.json. Run:
    python3 tools/build.py
It rewrites the HTML pages at the repo root plus assets/js/config.js.
No dependencies beyond the Python 3 standard library.
"""
import json, os, html, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CFG = json.loads((ROOT / "config/site.json").read_text())
S = CFG["services"]
P = S["piano-tuning"]; B = S["violin-bow-rehair"]
BRAND = CFG["brand"]
BASE = CFG["base_url"].rstrip("/")
WITHIN = CFG["confirm_within"]
ROBOTS = "index,follow" if CFG["indexable"] else "noindex,nofollow"
esc = html.escape

def money(n):
    return f"${n:,.0f}" if float(n).is_integer() else f"${n:,.2f}"

PP = money(P["price"]); BP = money(B["price"])

UTAH_TOWNS = ["Provo","Orem","Lehi","American Fork","Pleasant Grove","Lindon","Vineyard","Saratoga Springs",
              "Eagle Mountain","Alpine","Highland","Cedar Hills","Springville","Spanish Fork","Mapleton",
              "Salem","Payson","Santaquin","Elk Ridge","Woodland Hills","Cedar Fort","Genola"]
SLCO_TOWNS = ["Draper","Riverton","Herriman","Bluffdale","South Jordan","Sandy","West Jordan"]

def rel(depth):
    return "./" if depth == 0 else "../" * depth

def page(path, title, desc, body, depth, schema=None, sticky=None, canonical_path="", robots=None):
    r = rel(depth)
    canon = f"{BASE}/{canonical_path}"
    schema_tags = ""
    for s in (schema or []):
        schema_tags += '<script type="application/ld+json">' + json.dumps(s, ensure_ascii=False) + "</script>\n"
    preview = "" if CFG["indexable"] else '<div class="preview-bar">Preview site — not yet public. Booking requests sent from this site are real.</div>'
    sticky_html = ""
    body_class = ""
    if sticky:
        sticky_html = f'<div class="sticky-cta"><a class="btn block" href="{sticky[0]}" data-cta="sticky">{sticky[1]}</a></div>'
        body_class = ' class="has-sticky"'
    doc = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<meta name="robots" content="{robots or ROBOTS}">
<link rel="canonical" href="{canon}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:type" content="website">
<meta property="og:url" content="{canon}">
<meta name="theme-color" content="#1f3a5f">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='8' fill='%231f3a5f'/%3E%3Ctext x='16' y='22' font-size='16' text-anchor='middle' fill='white' font-family='Arial' font-weight='bold'%3EIC%3C/text%3E%3C/svg%3E">
<link rel="stylesheet" href="{r}assets/css/site.css">
{schema_tags}<script src="{r}assets/js/config.js"></script>
<script src="{r}assets/js/analytics.js" defer></script>
<script src="{r}assets/js/site.js" defer></script>
</head>
<body{body_class} data-root="{r}">
<a class="skip" href="#main">Skip to content</a>
{preview}
<header class="site-header">
  <div class="wrap">
    <a class="logo" href="{r}"><span class="logo-mark">IC</span>{BRAND}</a>
    <nav class="nav" aria-label="Main">
      <a href="{r}piano-tuning-utah-county/">Piano tuning</a>
      <a href="{r}violin-bow-rehair-utah-county/">Bow rehair</a>
      <a href="{r}faq/">FAQ</a>
      <a href="{r}contact/">Contact</a>
      <a class="btn small" href="{r}request/" data-cta="nav">Request a booking</a>
    </nav>
    <button class="nav-toggle" aria-expanded="false" aria-controls="mobile-nav">Menu</button>
  </div>
  <div class="mobile-nav" id="mobile-nav">
    <a href="{r}piano-tuning-utah-county/">Piano tuning — {PP}</a>
    <a href="{r}violin-bow-rehair-utah-county/">Violin bow rehair — {BP}</a>
    <a href="{r}request/">Request a booking</a>
    <a href="{r}faq/">FAQ</a>
    <a href="{r}policies/">Policies</a>
    <a href="{r}contact/">Contact</a>
  </div>
</header>
<main id="main">
{body}
</main>
<footer class="site-footer">
  <div class="wrap">
    <div class="cols">
      <div>
        <h4>{BRAND}</h4>
        <p>A new booking service for piano tuning and violin bow rehairs in Utah County, Utah. Services are performed by independent local technicians. {BRAND} coordinates booking, scheduling and customer support.</p>
      </div>
      <div>
        <h4>Services</h4>
        <ul>
          <li><a href="{r}piano-tuning-utah-county/">Piano tuning — {PP}</a></li>
          <li><a href="{r}violin-bow-rehair-utah-county/">Violin bow rehair — {BP}</a></li>
          <li><a href="{r}request/">Request a booking</a></li>
        </ul>
      </div>
      <div>
        <h4>Help</h4>
        <ul>
          <li><a href="{r}faq/">FAQ</a></li>
          <li><a href="{r}policies/">Policies &amp; terms</a></li>
          <li><a href="{r}contact/">Contact</a></li>
        </ul>
      </div>
    </div>
    <p class="fine">No payment is taken when you request a booking. You are only charged after a technician and appointment time are confirmed with you. © 2026 {BRAND}.</p>
  </div>
</footer>
{sticky_html}
</body>
</html>
"""
    out = ROOT / path
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(doc)
    print("wrote", out.relative_to(ROOT))

# ---------- shared fragments ----------
def how_it_works():
    return f"""
<div class="grid four">
  <div class="card"><div class="step-num">1</div><h3>Request</h3><p>Pick a service, enter your ZIP and contact details, and choose 2–3 times that work for you. Takes about two minutes.</p></div>
  <div class="card"><div class="step-num">2</div><h3>We confirm</h3><p>Within {WITHIN} we match your request with an independent local technician and confirm the time and the price with you.</p></div>
  <div class="card"><div class="step-num">3</div><h3>You decide</h3><p>Nothing is charged until you accept the confirmed technician and time. If it doesn't work for you, you owe nothing.</p></div>
  <div class="card"><div class="step-num">4</div><h3>Service &amp; follow-up</h3><p>The technician does the work. We follow up afterward to make sure you're happy and handle any questions.</p></div>
</div>"""

def piano_included():
    return f"""
<ul class="ticks">
  <li>Standard tuning of one acoustic piano (upright or grand) in your home</li>
  <li>Tuned to standard pitch (A440)</li>
  <li>Technician tells you about anything else they notice, with any extra work quoted before it's done</li>
  <li>Price confirmed with you before you're charged</li>
</ul>
<p class="hint"><strong>Pitch raise:</strong> if your piano hasn't been tuned in a long time it may be well below pitch and need a pitch raise first. If your answers suggest that, we quote it before the visit; if the technician finds it on site, they ask you first. You can always decline.</p>
<p class="hint"><strong>Not included:</strong> repairs, regulation, voicing, digital pianos and player systems — these are quoted separately.</p>"""

def bow_included():
    return f"""
<ul class="ticks">
  <li>Full rehair of one violin bow with new natural horsehair</li>
  <li>Old hair removed and the bow cleaned where the hair is fitted</li>
  <li>Turnaround and drop-off details confirmed before you commit</li>
  <li>Price confirmed with you before you're charged</li>
</ul>
<p class="hint"><strong>Viola, cello and bass bows</strong> are quoted before you commit. <strong>Not included:</strong> bow repairs such as tip, frog, eyelet, grip or winding work — quoted separately if needed.</p>"""

def coverage_block(r):
    towns = "".join(f"<li>{t}</li>" for t in UTAH_TOWNS)
    slco = ", ".join(SLCO_TOWNS)
    return f"""
<h2 id="coverage">Where we serve</h2>
<p>We're starting in <strong>Utah County, Utah</strong>:</p>
<ul class="towns">{towns}</ul>
<p>We also take requests from <strong>southern Salt Lake County</strong> ({slco}) and will confirm whether a technician covers your address. Somewhere else? Submit a request anyway — we'll check coverage and tell you honestly if we can't help.</p>"""

def honest_block():
    return f"""
<div class="note"><strong>How {BRAND} works:</strong> {BRAND} is a new local booking service. We don't employ technicians. Each request is matched with an independent technician who runs their own business, and we tell you who they are when we confirm your booking. {BRAND} handles booking, scheduling and customer support.</div>"""

TIMES = ["Morning (8am–12pm)","Afternoon (12–4pm)","Evening (4–7pm)","Any time that day"]

def window_fields(n, required):
    opts = "".join(f'<option>{t}</option>' for t in TIMES)
    req = "required" if required else ""
    label = f"Option {n}" + ("" if required else " <span class='hint'>(optional)</span>")
    return f"""
<div class="window">
  <div class="window-title">{label}</div>
  <div class="row2">
    <div><label for="w{n}_date">Date</label><input type="date" id="w{n}_date" name="w{n}_date" {req}></div>
    <div><label for="w{n}_time">Time of day</label><select id="w{n}_time" name="w{n}_time" {req}><option value="">Choose…</option>{opts}</select></div>
  </div>
</div>"""

def booking_form(preselect=None):
    def chk(k): return "checked" if preselect == k else ""
    return f"""
<div class="form-card" id="book">
<form id="booking-form" novalidate data-form="booking">
  <fieldset>
    <legend>1. Service</legend>
    <div class="choice" role="radiogroup">
      <label><input type="radio" name="service" value="piano-tuning" {chk('piano-tuning')} required><span>Piano tuning<span class="sub">{PP} {esc(P['price_note'])}</span></span></label>
      <label><input type="radio" name="service" value="violin-bow-rehair" {chk('violin-bow-rehair')}><span>Bow rehair<span class="sub">{BP} {esc(B['price_note'])}; viola/cello quoted</span></span></label>
    </div>
  </fieldset>

  <fieldset>
    <legend>2. Where</legend>
    <label for="zip">ZIP code</label>
    <input type="text" id="zip" name="zip" inputmode="numeric" autocomplete="postal-code" pattern="[0-9]{{5}}" maxlength="5" required placeholder="e.g. 84604">
    <div class="zip-msg" id="zip-msg" aria-live="polite"></div>
  </fieldset>

  <fieldset>
    <legend>3. Your instrument</legend>
    <div data-show-for="piano-tuning">
      <div class="row2">
        <div><label for="piano_type">Piano type</label>
          <select id="piano_type" name="piano_type"><option value="">Choose…</option><option>Upright / console / spinet</option><option>Grand / baby grand</option><option>Not sure</option></select></div>
        <div><label for="last_tuned">Last tuned</label>
          <select id="last_tuned" name="last_tuned"><option value="">Choose…</option><option>Within the last year</option><option>1–2 years ago</option><option>2–5 years ago</option><option>More than 5 years ago</option><option>Don't know</option></select></div>
      </div>
      <label for="piano_brand">Brand / anything we should know <span class="hint">(optional)</span></label>
      <input type="text" id="piano_brand" name="piano_brand" placeholder="e.g. Yamaha U1, stairs to the room, sticky keys">
    </div>
    <div data-show-for="violin-bow-rehair" hidden>
      <div class="row2">
        <div><label for="bow_instrument">Bow for</label>
          <select id="bow_instrument" name="bow_instrument"><option value="Violin">Violin ({BP})</option><option value="Viola">Viola (quoted)</option><option value="Cello">Cello (quoted)</option><option value="Bass">Bass (quoted)</option></select></div>
        <div><label for="bow_count">Number of bows</label>
          <select id="bow_count" name="bow_count"><option>1</option><option>2</option><option>3</option><option>4 or more</option></select></div>
      </div>
      <label for="bow_notes">Anything about the bow? <span class="hint">(optional)</span></label>
      <input type="text" id="bow_notes" name="bow_notes" placeholder="e.g. student bow, last rehaired 2 years ago, loose frog">
    </div>
  </fieldset>

  <fieldset>
    <legend>4. Preferred times</legend>
    <p class="hint" data-show-for="piano-tuning">Pick 2–3 options for the home visit. We'll confirm one of them, or suggest the closest available time.</p>
    <p class="hint" data-show-for="violin-bow-rehair" hidden>Pick 2–3 options for dropping off your bow. We'll confirm where and when, plus the expected turnaround.</p>
    {window_fields(1, True)}{window_fields(2, True)}{window_fields(3, False)}
  </fieldset>

  <fieldset>
    <legend>5. Contact details</legend>
    <label for="name">Full name</label>
    <input type="text" id="name" name="name" autocomplete="name" required>
    <div class="row2">
      <div><label for="email">Email</label><input type="email" id="email" name="email" autocomplete="email" required></div>
      <div><label for="phone">Mobile phone</label><input type="tel" id="phone" name="phone" autocomplete="tel" required placeholder="(801) 555-0123"></div>
    </div>
    <label for="notes">Notes <span class="hint">(optional)</span></label>
    <textarea id="notes" name="notes" placeholder="Gate code, best way to reach you, questions…"></textarea>
    <label for="heard">How did you hear about us? <span class="hint">(optional)</span></label>
    <select id="heard" name="heard"><option value="">Choose…</option><option>Google search</option><option>Google ad</option><option>Music teacher</option><option>Orchestra / school</option><option>Friend or family</option><option>Facebook / social</option><option>Other</option></select>
  </fieldset>

  <div class="hp" aria-hidden="true"><label>Leave this empty<input type="text" name="website" tabindex="-1" autocomplete="off"></label></div>

  <div class="price-box" id="price-box" aria-live="polite">
    <div>Your price</div>
    <div class="amount" id="price-amount">—</div>
    <p class="small" id="price-detail">Choose a service to see the price.</p>
    <p class="small"><strong>No payment now.</strong> You'll only be charged after we confirm a technician and time and you accept.</p>
  </div>

  <div class="form-error" id="form-error" role="alert"></div>
  <button class="btn block" type="submit" id="submit-btn">Request booking — no payment now</button>
  <p class="consent">By submitting, you agree we may contact you by email, phone or text about this request and share your details with the technician we match you with. See our <a href="{{ROOT}}policies/">policies</a>.</p>
</form>
</div>"""

def org_schema():
    return {"@context":"https://schema.org","@type":"Organization","name":BRAND,"url":BASE + "/",
            "areaServed":{"@type":"AdministrativeArea","name":"Utah County, Utah"}}

def service_schema(svc, url, desc, service_type):
    return {"@context":"https://schema.org","@type":"Service","name":f"{svc['name']} in Utah County",
            "serviceType":service_type,"description":desc,"url":url,
            "provider":{"@type":"Organization","name":BRAND,"url":BASE + "/"},
            "areaServed":[{"@type":"AdministrativeArea","name":"Utah County, Utah"},
                          {"@type":"City","name":"Provo, UT"},{"@type":"City","name":"Orem, UT"},
                          {"@type":"City","name":"Lehi, UT"},{"@type":"City","name":"American Fork, UT"},
                          {"@type":"City","name":"Spanish Fork, UT"},{"@type":"City","name":"Springville, UT"}],
            "offers":{"@type":"Offer","price":str(svc["price"]),"priceCurrency":"USD",
                      "description":svc["price_note"],"url":url + "#book"}}

def breadcrumb_schema(items):
    return {"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[
        {"@type":"ListItem","position":i+1,"name":n,"item":u} for i,(n,u) in enumerate(items)]}

# ---------- FAQ content (shared by FAQ page + schema) ----------
FAQ = [
 ("Who actually does the work?", f"Independent local technicians who run their own businesses. {BRAND} does not employ technicians. We match your request with a technician, tell you who they are when we confirm, and handle booking, scheduling and customer support."),
 ("When do I pay?", f"Not when you request. You're only charged after we've confirmed a technician and an appointment time with you and you've accepted. We'll explain exactly how payment works in your confirmation."),
 ("How fast will I hear back?", f"We aim to confirm a technician and time, or tell you we can't, within {WITHIN}. If none of your times work we'll suggest the closest alternatives."),
 ("Is the price really the price?", f"Piano tuning is {PP} for a standard tuning of one acoustic piano. A violin bow rehair is {BP}. If something extra is needed, like a pitch raise for a piano far below pitch or a viola/cello bow, we quote it before you commit, and you can decline."),
 ("What is a pitch raise?", "When a piano hasn't been tuned for a long time its overall pitch drops. A pitch raise is an extra pass that brings it close to standard pitch so a fine tuning will hold. Not every piano needs one. If yours might, we'll tell you the cost before the visit."),
 ("How often should a piano be tuned?", "Most home pianos are tuned about once a year; pianos that are played a lot, or are in rooms with big humidity swings, often benefit from twice a year. Your technician can recommend a schedule for your piano."),
 ("How does the bow rehair work?", "After we confirm, we'll tell you where and when to drop off your bow and the expected turnaround, which depends on the technician's schedule. You pick it up (or we arrange a handoff) when it's ready."),
 ("How often does a bow need rehairing?", "It depends on how much you play. Many active players rehair every 6–12 months. Signs it's time include missing or broken hairs, hair that won't hold rosin, or a bow that no longer grips the string well."),
 ("Can I cancel?", "Yes. Cancelling before your booking is confirmed is always free. After confirmation, you can cancel or reschedule free up to 24 hours before the appointment. For piano tunings, a late cancellation (under 24 hours) or a no-show carries a $35 fee to cover the technician's trip. Bow drop-offs have no cancellation fee."),
 ("What if I'm not happy, or something gets damaged?", f"Tell us within 7 days. We'll arrange a free redo with the same technician, or refund the service if a redo can't be arranged. Damage claims are handled by the technician's business and its insurance, and we help coordinate. {BRAND} is your first point of contact for support. Full terms are on the policies page."),
 ("Do you cover my area?", "We're starting in Utah County and also take requests from southern Salt Lake County. If you're outside those areas, submit a request and we'll check coverage and tell you honestly."),
 ("Do you offer other instruments or services?", "Not yet. We're starting with piano tuning and bow rehairs. If you need something else, send us a note through the contact page; it helps us decide what to add next."),
]

def faq_html(items):
    return "".join(f"<details><summary>{esc(q)}</summary><p>{esc(a)}</p></details>" for q,a in items)

def build():
    # ---------- HOME ----------
    r = rel(0)
    home = f"""
<section class="hero"><div class="wrap">
  <span class="eyebrow">Now taking requests in Utah County</span>
  <h1>Piano tuning and bow rehairs, with the price up front.</h1>
  <p class="lead">Tell us what you need and when you're free. We match your request with an independent local technician and confirm the time and price before you pay anything.</p>
  <div class="hero-ctas">
    <a class="btn" href="{r}request/?service=piano-tuning" data-cta="home-hero-piano">Request piano tuning — {PP}</a>
    <a class="btn secondary" href="{r}request/?service=violin-bow-rehair" data-cta="home-hero-bow">Request a bow rehair — {BP}</a>
  </div>
  <ul class="reassure"><li>No payment to request</li><li>Free cancellation before confirmation</li><li>Transparent, flat prices</li></ul>
</div></section>

<section><div class="wrap">
  <h2>Services</h2>
  <div class="grid two">
    <div class="card"><h3>Piano tuning</h3><div class="price">{PP} <small>{esc(P['price_note'])}</small></div>{piano_included()}
      <a class="btn block" href="{r}piano-tuning-utah-county/">Piano tuning details</a></div>
    <div class="card"><h3>Violin bow rehair</h3><div class="price">{BP} <small>{esc(B['price_note'])}</small></div>{bow_included()}
      <a class="btn block" href="{r}violin-bow-rehair-utah-county/">Bow rehair details</a></div>
  </div>
</div></section>

<section class="band"><div class="wrap">
  <h2 style="margin-top:0">How booking works</h2>
  {how_it_works()}
</div></section>

<section><div class="wrap">
  <h2>What happens after you request</h2>
  <div class="grid two">
    <div><ul class="ticks">
      <li>You get an email confirming we received your request.</li>
      <li>Within {WITHIN}, we contact you with a technician, a confirmed time and the final price — or let you know if we can't cover it.</li>
      <li>You accept or decline. No charge until you accept.</li>
      <li>After the service, we check in to make sure everything went well.</li>
    </ul></div>
    <div>{honest_block()}</div>
  </div>
  {coverage_block(r)}
  <p><a class="btn" href="{r}request/" data-cta="home-bottom">Request a booking</a> &nbsp; <a href="{r}faq/">Read the FAQ</a></p>
</div></section>
"""
    page("index.html", f"{BRAND} — Piano Tuning & Violin Bow Rehair in Utah County",
         f"Book piano tuning ({PP}) or a violin bow rehair ({BP}) in Utah County, UT. Flat, transparent prices. Independent local technicians. No payment until your appointment is confirmed.",
         home, 0, schema=[org_schema()], sticky=(f"{r}request/", "Request a booking — no payment now"))

    # ---------- PIANO ----------
    d = 1; r = rel(d)
    url = f"{BASE}/{P['slug']}/"
    pdesc = f"Piano tuning in Utah County, UT for a flat {PP}. Request a home visit in Provo, Orem, Lehi, American Fork, Spanish Fork and nearby. No payment until a technician and time are confirmed."
    body = f"""
<section class="hero"><div class="wrap">
  <div class="breadcrumbs"><a href="{r}">Home</a> › Piano tuning</div>
  <span class="eyebrow">Utah County · in-home</span>
  <h1>Piano tuning in Utah County — {PP}</h1>
  <p class="lead">A flat, up-front price for a standard in-home piano tuning in Provo, Orem, Lehi, American Fork, Spanish Fork and the rest of Utah County. Request a time below; we confirm an independent local technician and your appointment before you pay anything.</p>
  <ul class="reassure"><li>No payment to request</li><li>Pitch raise quoted before the visit</li><li>Free cancellation before confirmation</li></ul>
</div></section>
<section><div class="wrap">
  <div class="grid two">
    <div>
      <div class="card"><h2 style="margin-top:0">What's included</h2><div class="price">{PP} <small>{esc(P['price_note'])}</small></div>{piano_included()}</div>
      <h2>How it works</h2>
      <ol>
        <li><strong>Request</strong> a booking with 2–3 times that suit you.</li>
        <li><strong>We confirm</strong> an independent local piano technician, the time and the price within {WITHIN}.</li>
        <li><strong>You accept</strong> — only then are you charged.</li>
        <li><strong>The technician tunes your piano</strong> at your home. We follow up afterwards.</li>
      </ol>
      {honest_block()}
      <h2>Piano tuning questions</h2>
      {faq_html([FAQ[3], FAQ[4], FAQ[5], FAQ[0], FAQ[1]])}
      {coverage_block(r)}
    </div>
    <div>
      <h2 style="margin-top:0">Request your piano tuning</h2>
      {booking_form('piano-tuning').replace('{ROOT}', r)}
    </div>
  </div>
</div></section>
"""
    page(f"{P['slug']}/index.html", f"Piano Tuning in Utah County, UT — {PP} Flat Price | {BRAND}", pdesc, body, d,
         schema=[service_schema(P, url, pdesc, "Piano tuning"),
                 breadcrumb_schema([("Home", BASE + "/"), ("Piano tuning in Utah County", url)])],
         sticky=("#book", f"Request piano tuning — {PP}"), canonical_path=f"{P['slug']}/")

    # ---------- BOW ----------
    url = f"{BASE}/{B['slug']}/"
    bdesc = f"Violin bow rehair in Utah County, UT for a flat {BP}. Provo, Orem, Lehi, American Fork, Spanish Fork and nearby. Viola and cello bows quoted. No payment until your booking is confirmed."
    body = f"""
<section class="hero"><div class="wrap">
  <div class="breadcrumbs"><a href="{r}">Home</a> › Violin bow rehair</div>
  <span class="eyebrow">Utah County · drop-off</span>
  <h1>Violin bow rehair in Utah County — {BP}</h1>
  <p class="lead">A flat, published price for a full violin bow rehair in Provo, Orem, Lehi, American Fork, Spanish Fork and the rest of Utah County. Request a drop-off time below; we confirm an independent local bow technician, the turnaround and the price before you pay anything.</p>
  <ul class="reassure"><li>No payment to request</li><li>Viola &amp; cello bows quoted</li><li>Free cancellation before confirmation</li></ul>
</div></section>
<section><div class="wrap">
  <div class="grid two">
    <div>
      <div class="card"><h2 style="margin-top:0">What's included</h2><div class="price">{BP} <small>{esc(B['price_note'])}</small></div>{bow_included()}</div>
      <h2>How it works</h2>
      <ol>
        <li><strong>Request</strong> a rehair and pick 2–3 times you could drop off your bow.</li>
        <li><strong>We confirm</strong> an independent local bow technician, where to drop off, the turnaround and the price within {WITHIN}.</li>
        <li><strong>You accept</strong> — only then are you charged.</li>
        <li><strong>Your bow is rehaired</strong> and ready for pickup. We follow up afterwards.</li>
      </ol>
      {honest_block()}
      <h2>Bow rehair questions</h2>
      {faq_html([FAQ[6], FAQ[7], FAQ[3], FAQ[0], FAQ[1]])}
      <p class="hint">Teachers and orchestras: collecting several bows from your students? <a href="{r}contact/">Get in touch</a> about a group rehair day.</p>
      {coverage_block(r)}
    </div>
    <div>
      <h2 style="margin-top:0">Request your bow rehair</h2>
      {booking_form('violin-bow-rehair').replace('{ROOT}', r)}
    </div>
  </div>
</div></section>
"""
    page(f"{B['slug']}/index.html", f"Violin Bow Rehair in Utah County, UT — {BP} | {BRAND}", bdesc, body, d,
         schema=[service_schema(B, url, bdesc, "Violin bow rehair"),
                 breadcrumb_schema([("Home", BASE + "/"), ("Violin bow rehair in Utah County", url)])],
         sticky=("#book", f"Request a bow rehair — {BP}"), canonical_path=f"{B['slug']}/")

    # ---------- REQUEST ----------
    body = f"""
<section class="hero"><div class="wrap" style="max-width:720px">
  <h1>Request a booking</h1>
  <p class="lead">No payment now. We'll confirm a technician, time and price within {WITHIN}.</p>
  {booking_form().replace('{ROOT}', r)}
</div></section>"""
    page("request/index.html", f"Request a Booking | {BRAND}", f"Request piano tuning ({PP}) or a violin bow rehair ({BP}) in Utah County. No payment until your appointment is confirmed.", body, d, canonical_path="request/")

    # ---------- CONFIRMATION ----------
    body = f"""
<section class="hero"><div class="wrap" style="max-width:720px">
  <span class="eyebrow">Request received</span>
  <h1>Thanks — we've got your request.</h1>
  <p class="lead" id="conf-lead">Your request reference is <strong id="conf-id">—</strong>.</p>
  <div class="card">
    <h2 style="margin-top:0">What happens next</h2>
    <ol>
      <li><strong>Check your email.</strong> We'll email you a copy of your request (check spam if you don't see it).</li>
      <li><strong>We match a technician.</strong> Within {WITHIN} we'll contact you with an independent local technician, a confirmed time and the final price — or tell you honestly if we can't cover your request.</li>
      <li><strong>You accept or decline.</strong> <strong>Nothing has been charged.</strong> You're only charged after you accept the confirmed booking.</li>
      <li><strong>Service and follow-up.</strong> After the appointment we check in to make sure everything went well.</li>
    </ol>
    <p>Need to change or cancel? Reply to the confirmation email or use the <a href="{r}contact/">contact page</a>. Cancelling before confirmation is always free.</p>
  </div>
  <div class="card" id="conf-summary" hidden style="margin-top:16px">
    <h3 style="margin-top:0">Your request</h3>
    <dl class="summary" id="conf-dl"></dl>
  </div>
  <p style="margin-top:20px"><a href="{r}">Back to home</a></p>
</div></section>"""
    page("request-received/index.html", f"Request Received | {BRAND}", "Your booking request has been received.", body, d, canonical_path="request-received/", robots="noindex,follow")

    # ---------- FAQ ----------
    faq_schema = {"@context":"https://schema.org","@type":"FAQPage","mainEntity":[
        {"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in FAQ]}
    body = f"""
<section class="hero"><div class="wrap" style="max-width:780px">
  <h1>Frequently asked questions</h1>
  {faq_html(FAQ)}
  <p style="margin-top:20px">Still have a question? <a href="{r}contact/">Contact us</a>.</p>
  <p><a class="btn" href="{r}request/" data-cta="faq">Request a booking</a></p>
</div></section>"""
    page("faq/index.html", f"FAQ — Piano Tuning & Bow Rehair Booking | {BRAND}", "How InstrumentCare booking works: who does the work, when you pay, pricing, pitch raises, bow rehairs, cancellations and coverage in Utah County.", body, d, schema=[faq_schema], canonical_path="faq/")

    # ---------- POLICIES ----------
    POL = CFG.get("policy", {})
    FEE = money(POL.get("late_cancel_fee_piano", 35)); HRS = POL.get("late_cancel_hours", 24); RD = POL.get("redo_days", 7)
    body = f"""
<section class="hero"><div class="wrap" style="max-width:820px">
  <h1>Policies &amp; terms</h1>
  <p class="hint">Last updated November 30, 2026.</p>

  <h2>1. What {BRAND} does</h2>
  <p>{BRAND} is a booking and coordination service. We take your request, match it with an independent local technician, confirm the appointment and price with you, and provide customer support before and after the service. <strong>{BRAND} is not the service provider</strong> and does not perform repairs or tuning itself.</p>

  <h2>2. Independent technicians</h2>
  <p>Services are performed by <strong>independent technicians</strong> who run their own businesses. They are not employees or agents of {BRAND}. The technician is responsible for performing the work and for the quality of their workmanship. We tell you who your technician is when we confirm your booking, and you may decline before you're charged.</p>

  <h2>3. Customer support</h2>
  <p>{BRAND} is your first point of contact for questions, scheduling changes, complaints, refunds and claims. Reach us through the <a href="{r}contact/">contact page</a> or by replying to any of our emails.</p>

  <h2>4. Prices and quotes</h2>
  <p>Our published prices are {PP} for a standard tuning of one acoustic piano in your home and {BP} for a full rehair of one violin bow. Anything extra, such as a pitch raise, a viola, cello or bass bow, or repairs, is quoted to you before the work is done, and you may decline it.</p>

  <h2>5. Payment</h2>
  <p><strong>Requesting a booking is free and no payment is taken.</strong> You're only charged after we have confirmed a technician and an appointment time with you <em>and</em> you have accepted. We'll explain how payment works in your confirmation.</p>

  <h2>6. Cancellations and rescheduling</h2>
  <ul>
    <li><strong>Before your booking is confirmed:</strong> cancel any time, free.</li>
    <li><strong>After confirmation:</strong> cancel or reschedule for free up to {HRS} hours before your appointment. Anything you've paid is refunded in full.</li>
    <li><strong>Piano tuning, late cancellation or no-show:</strong> if you cancel less than {HRS} hours before the visit, or the technician arrives and can't reach the piano, a {FEE} fee applies to cover the technician's trip. The rest of anything you've paid is refunded.</li>
    <li><strong>Bow rehair drop-off:</strong> no cancellation fee. If plans change, just tell us before you drop off your bow.</li>
    <li><strong>If the technician cancels:</strong> you choose a full refund or a new time.</li>
  </ul>

  <h2>7. Satisfaction, redo and refunds</h2>
  <p>If you're not happy with the work, tell us within <strong>{RD} days</strong> of the service. We'll arrange for the same technician to correct it at no extra cost. If a redo can't be arranged within a reasonable time, we'll refund what you paid for that service. Refunds go back to your original payment method.</p>

  <h2>8. Damage claims</h2>
  <p>{BRAND} is not the service provider. If you believe your instrument was damaged during a service, contact us within {RD} days with a description and photos. Damage claims are handled by the independent technician's business, including through their own insurance where they carry it. We'll pass your claim to the technician, share their business details with you, and help coordinate a resolution. {BRAND} does not insure instruments. If the work wasn't performed as described, we'll refund the amount you paid to {BRAND} for that service.</p>
  <p>Normal wear, pre-existing conditions, and problems caused by an instrument's age or condition aren't treated as damage. One example is old or corroded strings that break during tuning. Technicians try to point out risks like these before starting.</p>

  <h2>9. Privacy</h2>
  <p>We collect the details you enter (name, contact details, ZIP, instrument information, preferred times and notes) plus basic information about how you found the site. We use them only to handle your request, and we share them with the technician we match you with. We use a few service providers to run the site: a form-processing service, email, Google Sheets, and anonymous page-view counters that use no cookies or personal data. We don't sell your information. To have your information deleted, contact us.</p>

  <h2>10. Service area</h2>
  <p>We currently serve Utah County, Utah, and take requests from southern Salt Lake County. Requests from other areas are accepted only if we can confirm coverage.</p>
</div></section>"""
    page("policies/index.html", f"Policies & Terms | {BRAND}", "InstrumentCare policies: independent technicians, customer support, pricing, payment only after confirmation, cancellations, refunds, damage claims and privacy.", body, d, canonical_path="policies/")

    # ---------- CONTACT ----------
    email = CFG.get("contact_email") or ""
    if email:
        u, dom = email.split("@")
        email_line = f'<p>Email: <a class="js-email" data-u="{esc(u)}" data-d="{esc(dom)}" href="#">{esc(u)} [at] {esc(dom)}</a></p>'
    else:
        email_line = ""
    body = f"""
<section class="hero"><div class="wrap" style="max-width:720px">
  <h1>Contact us</h1>
  <p class="lead">Questions, changes to a request, teacher or orchestra group rehairs, or a technician interested in working with us — send a note and we'll reply within {WITHIN}.</p>
  {email_line}
  <div class="form-card">
  <form id="contact-form" novalidate data-form="contact">
    <label for="c_name">Name</label><input type="text" id="c_name" name="name" autocomplete="name" required>
    <div class="row2">
      <div><label for="c_email">Email</label><input type="email" id="c_email" name="email" autocomplete="email" required></div>
      <div><label for="c_phone">Phone <span class="hint">(optional)</span></label><input type="tel" id="c_phone" name="phone" autocomplete="tel"></div>
    </div>
    <label for="c_topic">Topic</label>
    <select id="c_topic" name="topic"><option>Question about a service</option><option>Change or cancel a request</option><option>Teacher / orchestra group rehair</option><option>I'm a technician</option><option>Other</option></select>
    <label for="c_msg">Message</label><textarea id="c_msg" name="notes" required></textarea>
    <div class="hp" aria-hidden="true"><label>Leave this empty<input type="text" name="website" tabindex="-1" autocomplete="off"></label></div>
    <div class="form-error" id="contact-error" role="alert"></div>
    <button class="btn block" type="submit">Send message</button>
    <p class="consent" id="contact-ok" hidden></p>
  </form>
  </div>
</div></section>"""
    page("contact/index.html", f"Contact | {BRAND}", "Contact InstrumentCare about piano tuning or bow rehair bookings in Utah County.", body, d, canonical_path="contact/")

    # ---------- 404 ----------
    body = f"""<section class="hero"><div class="wrap"><h1>Page not found</h1><p><a href="/instrumentcare/">Go to the home page</a></p></div></section>"""
    (ROOT / "404.html").write_text(f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="robots" content="noindex"><title>Not found | {BRAND}</title><link rel="stylesheet" href="/instrumentcare/assets/css/site.css"></head><body><main>{body}</main></body></html>')

    # ---------- robots / sitemap ----------
    pages = ["", f"{P['slug']}/", f"{B['slug']}/", "request/", "faq/", "policies/", "contact/"]
    (ROOT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
        "".join(f"  <url><loc>{BASE}/{p}</loc><lastmod>{datetime.date.today().isoformat()}</lastmod></url>\n" for p in pages) + "</urlset>\n")
    if CFG["indexable"]:
        (ROOT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {BASE}/sitemap.xml\n")
    else:
        (ROOT / "robots.txt").write_text("# Preview: not yet public. Flip indexable=true in config/site.json when approved.\nUser-agent: *\nDisallow: /\n")

    # ---------- JS config ----------
    js_cfg = {
        "brand": BRAND, "formEndpoint": CFG["form_endpoint"], "formBackend": CFG.get("form_backend", "apps_script"), "contactEmail": CFG.get("contact_email", ""), "analytics": CFG["analytics"],
        "confirmWithin": WITHIN,
        "services": {k: {"name": v["name"], "price": v["price"], "priceNote": v["price_note"], "addons": v["addons"]} for k, v in S.items()},
        "coverage": CFG["coverage"],
    }
    (ROOT / "assets/js/config.js").write_text("/* GENERATED by tools/build.py from config/site.json — edit that file, not this one. */\nwindow.IC_CONFIG = " + json.dumps(js_cfg, indent=2, ensure_ascii=False) + ";\n")
    print("wrote assets/js/config.js")

if __name__ == "__main__":
    build()
