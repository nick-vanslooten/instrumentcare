/* InstrumentCare analytics shim.
 * Loads GA4 and/or GoatCounter only if an ID is set in config/site.json.
 * Everything calls window.icTrack(eventName, params) so the rest of the code never
 * cares which provider is active. Conversion event: "generate_lead". */
(function () {
  var cfg = (window.IC_CONFIG && window.IC_CONFIG.analytics) || {};
  var queue = [];
  window.icTrack = function (name, params) {
    params = params || {};
    try {
      if (window.gtag) window.gtag('event', name, params);
      if (window.goatcounter && window.goatcounter.count) {
        window.goatcounter.count({ path: 'event/' + name + (params.service ? '/' + params.service : ''), title: name, event: true });
      } else if (cfg.goatcounter_code) { queue.push([name, params]); }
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
})();
