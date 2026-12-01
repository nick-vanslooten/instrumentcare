/* InstrumentCare site behaviour: nav, attribution capture, booking + contact forms, confirmation page. */
(function () {
  'use strict';
  var C = window.IC_CONFIG || {};
  var ROOT = document.body.getAttribute('data-root') || './';
  var track = function (n, p) { if (window.icTrack) window.icTrack(n, p); };
  var $ = function (s, el) { return (el || document).querySelector(s); };
  var $$ = function (s, el) { return Array.prototype.slice.call((el || document).querySelectorAll(s)); };

  /* ---------- mobile nav ---------- */
  var tog = $('.nav-toggle'), mnav = $('#mobile-nav');
  if (tog && mnav) tog.addEventListener('click', function () {
    var open = mnav.classList.toggle('open'); tog.setAttribute('aria-expanded', open ? 'true' : 'false');
  });

  /* ---------- email links assembled in JS (keeps the address away from simple scrapers) ---------- */
  $$('.js-email').forEach(function (a) {
    var e = a.getAttribute('data-u') + '@' + a.getAttribute('data-d'); a.href = 'mailto:' + e; a.textContent = e;
  });

  /* ---------- hide sticky CTA while the booking form is on screen ---------- */
  var sticky = $('.sticky-cta'), bookEl = $('#book');
  if (sticky && bookEl && 'IntersectionObserver' in window) {
    new IntersectionObserver(function (es) { sticky.style.display = es[0].isIntersecting ? 'none' : ''; }, { threshold: 0 }).observe(bookEl);
  }

  /* ---------- attribution (UTM / gclid / referrer), first + last touch ---------- */
  var KEYS = ['utm_source', 'utm_medium', 'utm_campaign', 'utm_term', 'utm_content', 'gclid', 'fbclid', 'ref'];
  function readStore(k, store) { try { return JSON.parse(store.getItem(k) || 'null'); } catch (e) { return null; } }
  function writeStore(k, v, store) { try { store.setItem(k, JSON.stringify(v)); } catch (e) {} }
  (function captureAttribution() {
    var qs = new URLSearchParams(location.search), touch = {}, has = false;
    KEYS.forEach(function (k) { var v = qs.get(k); if (v) { touch[k] = v.slice(0, 200); has = true; } });
    var extRef = document.referrer && document.referrer.indexOf(location.host) === -1 ? document.referrer : '';
    if (has || extRef || !readStore('ic_first', localStorage)) {
      touch.referrer = extRef; touch.landing_page = location.pathname + location.search; touch.ts = new Date().toISOString();
      if (!readStore('ic_first', localStorage)) writeStore('ic_first', touch, localStorage);
      if (has || extRef) writeStore('ic_last', touch, localStorage);
    }
  })();
  function attribution() {
    var f = readStore('ic_first', localStorage) || {}, l = readStore('ic_last', localStorage) || f;
    var o = {};
    KEYS.forEach(function (k) { o[k] = l[k] || f[k] || ''; });
    o.first_referrer = f.referrer || ''; o.first_landing_page = f.landing_page || ''; o.first_seen = f.ts || '';
    o.last_referrer = l.referrer || ''; o.submit_page = location.pathname;
    return o;
  }
  $$('[data-cta]').forEach(function (a) { a.addEventListener('click', function () { track('cta_click', { cta: a.getAttribute('data-cta') }); }); });

  /* ---------- coverage ---------- */
  function coverage(zip) {
    var cv = C.coverage || {};
    if (!/^\d{5}$/.test(zip)) return null;
    if ((cv.utah_county_zips || []).indexOf(zip) > -1) return { code: 'utah-county', cls: 'ok', msg: '✓ You\u2019re in our Utah County service area.' };
    if ((cv.south_slco_zips || []).indexOf(zip) > -1) return { code: 'south-slco', cls: 'ok', msg: '✓ Southern Salt Lake County — we take requests here and will confirm a technician covers your address.' };
    return { code: 'check-coverage', cls: 'warn', msg: 'This ZIP is outside our current area. You can still send your request — we\u2019ll check coverage and tell you honestly if we can\u2019t help.' };
  }

  /* ---------- POST helper (Apps Script web app; text/plain avoids CORS preflight) ---------- */
  /* Backends (config/site.json -> form_backend):
   *  "formsubmit"  : POST JSON to FormSubmit's AJAX endpoint; each request arrives by email and is synced to the
   *                  Bookings sheet (see docs/operations.md). Request ID is generated here.
   *  "apps_script" : POST to a Google Apps Script web app that writes the sheet + sends emails itself. */
  function newRequestId() {
    var d = new Date(), y = String(d.getFullYear()).slice(2), m = ('0' + (d.getMonth() + 1)).slice(-2), dd = ('0' + d.getDate()).slice(-2);
    var a = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789', r = '';
    for (var i = 0; i < 4; i++) r += a.charAt(Math.floor(Math.random() * a.length));
    return 'IC-' + y + m + dd + '-' + r;
  }
  function isTest(p) { return /\bTEST\b/.test(String(p.name || '')) || /\bTEST\b/.test(String(p.notes || '')); }
  function post(payload) {
    if (!C.formEndpoint) return Promise.resolve({ ok: true, preview: true, id: 'PREVIEW-' + Date.now().toString(36).toUpperCase() });
    if (C.formBackend === 'formsubmit') {
      var id = newRequestId(), test = isTest(payload);
      payload.request_id = id;
      var body = {
        _subject: (test ? '[TEST] ' : '') + 'InstrumentCare ' + payload.type + ' ' + id + ': ' + (payload.service_name || '') + (payload.zip ? ' ' + payload.zip : ''),
        _template: 'table', _captcha: 'false', _replyto: payload.email,
        'Request ID': id, 'Type': payload.type, 'Service': payload.service_name || '', 'Price quoted': payload.price_quoted || '',
        'ZIP': payload.zip || '', 'Coverage': payload.coverage || '', 'Name': payload.name, 'Email': payload.email, 'Phone': payload.phone || '',
        'Instrument': payload.instrument_details || '', 'Window 1': payload.window_1 || '', 'Window 2': payload.window_2 || '', 'Window 3': payload.window_3 || '',
        'Notes': payload.notes || '', 'Heard about us': payload.heard || '',
        'Source': [payload.utm_source, payload.utm_medium, payload.utm_campaign].filter(Boolean).join(' / ') || (payload.first_referrer || 'direct'),
        payload_json: JSON.stringify(payload)
      };
      if (payload.website) return Promise.resolve({ ok: true, id: id });   // honeypot: drop silently
      return fetch(C.formEndpoint, { method: 'POST', headers: { 'Content-Type': 'application/json', 'Accept': 'application/json' }, body: JSON.stringify(body) })
        .then(function (r) { return r.json().catch(function () { return {}; }).then(function (j) {
          var ok = r.ok && (j.success === true || j.success === 'true');
          return ok ? { ok: true, id: id } : { ok: false, error: j.message || ('HTTP ' + r.status) };
        }); });
    }
    return fetch(C.formEndpoint, { method: 'POST', headers: { 'Content-Type': 'text/plain;charset=utf-8' }, body: JSON.stringify(payload), redirect: 'follow' })
      .then(function (r) { return r.json(); });
  }
  function clientId() {
    var id = readStore('ic_cid', localStorage);
    if (!id) { id = Math.random().toString(36).slice(2) + Date.now().toString(36); writeStore('ic_cid', id, localStorage); }
    return id;
  }

  /* ---------- booking form ---------- */
  var bf = $('#booking-form');
  if (bf) {
    var params = new URLSearchParams(location.search), pre = params.get('service');
    if (pre) { var rb = bf.querySelector('input[name=service][value="' + pre + '"]'); if (rb) rb.checked = true; }
    var tm = new Date(Date.now() + 864e5), minD = tm.getFullYear() + '-' + ('0' + (tm.getMonth() + 1)).slice(-2) + '-' + ('0' + tm.getDate()).slice(-2);
    $$('input[type=date]', bf).forEach(function (i) { i.min = minD; });
    var started = false;
    bf.addEventListener('focusin', function () { if (!started) { started = true; track('form_start', { service: svc() || 'none' }); } });

    function svc() { var c = bf.querySelector('input[name=service]:checked'); return c ? c.value : ''; }
    function priceInfo() {
      var s = svc(); if (!s) return null;
      var d = C.services[s], price = d.price, label = '$' + price, detail = d.name + ' — ' + d.priceNote + '. ' + d.addons, quoted = false;
      if (s === 'violin-bow-rehair') {
        var inst = bf.bow_instrument.value, n = bf.bow_count.value, num = n === '4 or more' ? 4 : parseInt(n, 10);
        if (inst !== 'Violin') { quoted = true; label = 'Quoted'; detail = inst + ' bow rehairs are quoted before you commit. Violin bows are $' + price + ' each.'; }
        else if (num > 1) { label = '$' + (price * num) + (n === '4 or more' ? '+' : ''); detail = n + ' violin bows × $' + price + ' each.'; }
        else { detail = 'One violin bow rehair. ' + d.addons; }
      } else {
        var lt = bf.last_tuned.value;
        detail = 'Standard tuning of one acoustic piano in your home.';
        if (lt === '2–5 years ago' || lt === 'More than 5 years ago' || lt === "Don't know") detail += ' Because it may not have been tuned recently, it might need a pitch raise — if so, we\u2019ll quote it before the visit and you can decline.';
      }
      return { label: label, detail: detail, quoted: quoted, base: price };
    }
    function refresh() {
      var s = svc();
      $$('[data-show-for]', bf).forEach(function (el) { el.hidden = el.getAttribute('data-show-for') !== s; });
      bf.piano_type.required = s === 'piano-tuning';
      var p = priceInfo();
      $('#price-amount').textContent = p ? p.label : '—';
      $('#price-detail').textContent = p ? p.detail : 'Choose a service to see the price.';
    }
    bf.addEventListener('change', refresh); refresh();

    var zip = bf.zip, zmsg = $('#zip-msg');
    zip.addEventListener('input', function () {
      zip.value = zip.value.replace(/\D/g, '').slice(0, 5);
      var c = coverage(zip.value);
      zmsg.className = 'zip-msg' + (c ? ' ' + c.cls : ''); zmsg.textContent = c ? c.msg : '';
    });

    function fail(msg, el) { var e = $('#form-error'); e.textContent = msg; e.classList.add('show'); if (el) el.focus(); return false; }
    function validate() {
      $('#form-error').classList.remove('show');
      if (!svc()) return fail('Please choose a service.');
      if (!/^\d{5}$/.test(zip.value)) return fail('Please enter a 5-digit ZIP code.', zip);
      if (svc() === 'piano-tuning' && !bf.piano_type.value) return fail('Please choose your piano type (or "Not sure").', bf.piano_type);
      for (var i = 1; i <= 2; i++) {
        if (!bf['w' + i + '_date'].value) return fail('Please choose a date for time option ' + i + '.', bf['w' + i + '_date']);
        if (!bf['w' + i + '_time'].value) return fail('Please choose a time of day for option ' + i + '.', bf['w' + i + '_time']);
      }
      if (!bf.elements.namedItem('name').value.trim()) return fail('Please enter your name.', bf.elements.namedItem('name'));
      if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(bf.email.value.trim())) return fail('Please enter a valid email address.', bf.email);
      if (bf.phone.value.replace(/\D/g, '').length < 10) return fail('Please enter a phone number we can call or text.', bf.phone);
      return true;
    }
    function win(i) {
      var d = bf['w' + i + '_date'].value, t = bf['w' + i + '_time'].value; if (!d) return '';
      var pr = d.split('-'), dt = new Date(+pr[0], +pr[1] - 1, +pr[2]);
      var nice = dt.toLocaleDateString('en-US', { weekday: 'short', month: 'short', day: 'numeric' });
      return nice + ' (' + d + ') — ' + (t || 'any time');
    }

    bf.addEventListener('submit', function (ev) {
      ev.preventDefault();
      if (!validate()) return;
      var s = svc(), p = priceInfo(), cov = coverage(zip.value), btn = $('#submit-btn');
      var details = s === 'piano-tuning'
        ? ['Piano: ' + bf.piano_type.value, 'Last tuned: ' + (bf.last_tuned.value || 'not given'), bf.piano_brand.value ? 'Notes: ' + bf.piano_brand.value : ''].filter(Boolean).join(' | ')
        : ['Bow: ' + bf.bow_instrument.value, 'Count: ' + bf.bow_count.value, bf.bow_notes.value ? 'Notes: ' + bf.bow_notes.value : ''].filter(Boolean).join(' | ');
      var payload = {
        type: 'booking', service: s, service_name: C.services[s].name, price_quoted: p.label, price_detail: p.detail, unit_price: p.base,
        zip: zip.value, coverage: cov.code, name: bf.elements.namedItem('name').value.trim(), email: bf.email.value.trim(), phone: bf.phone.value.trim(),
        instrument_details: details, window_1: win(1), window_2: win(2), window_3: win(3), notes: bf.notes.value.trim(), heard: bf.heard.value,
        website: bf.website.value, client_id: clientId(), user_agent: navigator.userAgent.slice(0, 250), submitted_at_client: new Date().toISOString()
      };
      var a = attribution(); for (var k in a) payload[k] = a[k];
      btn.disabled = true; btn.textContent = 'Sending…';
      post(payload).then(function (res) {
        if (!res || !res.ok) throw new Error((res && res.error) || 'Unknown error');
        track('generate_lead', { service: s, value: p.base, currency: 'USD', coverage: cov.code, source: payload.utm_source || payload.first_referrer || 'direct' });
        try { sessionStorage.setItem('ic_last_request', JSON.stringify({ id: res.id, preview: !!res.preview, service: payload.service_name, price: p.label, zip: payload.zip, coverage: cov.msg, w1: payload.window_1, w2: payload.window_2, w3: payload.window_3, email: payload.email })); } catch (e) {}
        location.href = ROOT + 'request-received/?id=' + encodeURIComponent(res.id);
      }).catch(function (err) {
        btn.disabled = false; btn.textContent = 'Request booking — no payment now';
        track('form_error', { service: s });
        fail('Sorry — we couldn\u2019t send your request (' + err.message + '). Please try again in a moment, or use the contact page.');
      });
    });
  }

  /* ---------- confirmation page ---------- */
  var cid = $('#conf-id');
  if (cid) {
    var q = new URLSearchParams(location.search), id = q.get('id') || '—', data = null;
    try { data = JSON.parse(sessionStorage.getItem('ic_last_request') || 'null'); } catch (e) {}
    cid.textContent = id;
    if (data && data.id === id) {
      var dl = $('#conf-dl'), rows = [['Service', data.service], ['Price', data.price + ' — not charged yet'], ['ZIP', data.zip + ' · ' + data.coverage], ['Preferred times', [data.w1, data.w2, data.w3].filter(Boolean).join('\n')], ['We\u2019ll email', data.email]];
      rows.forEach(function (r) { var dt = document.createElement('dt'), dd = document.createElement('dd'); dt.textContent = r[0]; dd.textContent = r[1]; dd.style.whiteSpace = 'pre-line'; dl.appendChild(dt); dl.appendChild(dd); });
      $('#conf-summary').hidden = false;
      if (data.preview) $('#conf-lead').insertAdjacentHTML('beforeend', '<br><em>Preview mode: the booking backend isn\u2019t connected yet, so this request was not recorded.</em>');
    }
  }

  /* ---------- contact form ---------- */
  var cf = $('#contact-form');
  if (cf) cf.addEventListener('submit', function (ev) {
    ev.preventDefault();
    var err = $('#contact-error'); err.classList.remove('show');
    if (!cf.elements.namedItem('name').value.trim() || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(cf.email.value.trim()) || !cf.notes.value.trim()) {
      err.textContent = 'Please add your name, a valid email and a message.'; err.classList.add('show'); return;
    }
    var payload = { type: 'contact', service: 'contact', service_name: 'Contact: ' + cf.topic.value, name: cf.elements.namedItem('name').value.trim(), email: cf.email.value.trim(), phone: cf.phone.value.trim(), notes: cf.notes.value.trim(), website: cf.website.value, client_id: clientId(), user_agent: navigator.userAgent.slice(0, 250) };
    var a = attribution(); for (var k in a) payload[k] = a[k];
    var b = cf.querySelector('button'); b.disabled = true; b.textContent = 'Sending…';
    post(payload).then(function (res) {
      if (!res || !res.ok) throw new Error((res && res.error) || 'Unknown error');
      track('contact_submit', { topic: cf.topic.value });
      cf.querySelectorAll('input,select,textarea,button').forEach(function (el) { el.disabled = true; });
      var ok = $('#contact-ok'); ok.hidden = false;
      ok.textContent = res.preview ? 'Preview mode: the backend isn\u2019t connected yet, so this message was not recorded.' : 'Thanks — your message was sent (ref ' + res.id + '). We\u2019ll reply within ' + C.confirmWithin + '.';
    }).catch(function (e2) { b.disabled = false; b.textContent = 'Send message'; err.textContent = 'Sorry — that didn\u2019t send (' + e2.message + '). Please try again.'; err.classList.add('show'); });
  });
})();
