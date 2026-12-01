/* InstrumentCare analytics shim.
 * 1) Abacus counters (free, no account, no cookies, no personal data): page views, first-time visitors by day
 *    and by source, and event counts (form_start, generate_lead, ...). Read them with tools/analytics_report.py.
 * 2) GA4 and/or GoatCounter load only if an ID is set in config/site.json.
 * Visit any page with ?ic_internal=1 to exclude your own browser (?ic_internal=0 to undo).
 * Everything calls window.icTrack(eventName, params) so the rest of the code never
 * cares which provider is active. Conversion event: "generate_lead". */
(function () {
  var cfg = (window.IC_CONFIG && window.IC_CONFIG.analytics) || {};
  var queue = [];
  var NS = cfg.abacus_namespace, API = 'https://abacus.jasoncameron.dev/hit/';
  try {
    var qi = new URLSearchParams(location.search).get('ic_internal');
    if (qi === '1') localStorage.setItem('ic_internal', '1');
    if (qi === '0') localStorage.removeItem('ic_internal');
  } catch (e) {}
  var internal = false; try { internal = localStorage.getItem('ic_internal') === '1'; } catch (e) {}
  function day() { var d = new Date(); return d.getFullYear() + ('0' + (d.getMonth() + 1)).slice(-2) + ('0' + d.getDate()).slice(-2); }
  function clean(k) { return String(k).toLowerCase().replace(/[^a-z0-9_.-]+/g, '-').replace(/^-+|-+$/g, '').slice(0, 60) || 'none'; }
  function hit(key) {
    if (!NS || internal) return;
    try { fetch(API + NS + '/' + clean(key), { mode: 'cors', keepalive: true, credentials: 'omit' }).catch(function () {}); } catch (e) {}
  }
  window.icHit = hit;
  window.icTrack = function (name, params) {
    params = params || {};
    try {
      if (window.gtag) window.gtag('event', name, params);
      if (window.goatcounter && window.goatcounter.count) {
        window.goatcounter.count({ path: 'event/' + name + (params.service ? '/' + params.service : ''), title: name, event: true });
      } else if (cfg.goatcounter_code) { queue.push([name, params]); }
      hit('ev_' + name); hit('ev_' + name + '_' + day());
      if (params.service) hit('ev_' + name + '_' + params.service);
      if (name === 'generate_lead') hit('lead_src_' + (params.source || 'direct'));
      if (window.IC_DEBUG) console.log('[icTrack]', name, params);
    } catch (e) {}
  };
  if (cfg.ga4_measurement_id) {
    var s = document.createElement('script');
    s.async = true; s.src = 'https://www.googletagmanager.com/gtag/js?id=' + encodeURIComponent(cfg.ga4_measurement_id);
    document.head.appendChild(s);
    window.dataLayer = window.dataLayer || [];
    window.gtag = function () { window.dataLayer.push(arguments); };
    window.gtag('js', new Date());
    window.gtag('config', cfg.ga4_measurement_id, { anonymize_ip: true });
  }
  if (cfg.goatcounter_code) {
    var g = document.createElement('script');
    g.async = true; g.src = 'https://gc.zgo.at/count.js';
    g.setAttribute('data-goatcounter', 'https://' + cfg.goatcounter_code + '.goatcounter.com/count');
    g.onload = function () { queue.splice(0).forEach(function (q) { window.icTrack(q[0], q[1]); }); };
    document.head.appendChild(g);
  }
  /* page view + first-visit counters */
  (function () {
    var path = location.pathname.replace(/^\/instrumentcare/, '').replace(/index\.html$/, '') || '/';
    hit('pv_all'); hit('pv_' + day()); hit('pv_' + (path === '/' ? 'home' : path.replace(/\//g, '')));
    var seen = null; try { seen = localStorage.getItem('ic_seen'); } catch (e) {}
    if (!seen) {
      try { localStorage.setItem('ic_seen', day()); } catch (e) {}
      var q = new URLSearchParams(location.search), src = q.get('utm_source') || (q.get('gclid') ? 'google-ads' : '');
      if (!src && document.referrer) { try { src = 'ref-' + new URL(document.referrer).hostname.replace(/^www\./, ''); } catch (e) {} }
      hit('uv_all'); hit('uv_' + day()); hit('uvsrc_' + (src || 'direct'));
    }
  })();
})();
