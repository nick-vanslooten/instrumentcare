/**
 * InstrumentCare booking backend — Google Apps Script web app (free).
 *
 * Bound to the "InstrumentCare Bookings" Google Sheet. Receives booking + contact
 * submissions from the static site, appends them to the "Bookings" tab, emails the
 * owner, and sends the customer an automatic confirmation email.
 *
 * Setup: see apps-script/SETUP.md. No secrets live in this file.
 * Optional Script Properties (Project Settings → Script properties):
 *   NOTIFY_EMAIL     where new-request alerts go (default: the account that deployed)
 *   REPLY_TO         reply-to address on customer emails (default: NOTIFY_EMAIL)
 *   SEND_CUSTOMER_EMAIL  "false" to turn off customer confirmations (default on)
 *   SITE_URL         e.g. https://nick-vanslooten.github.io/instrumentcare
 */
var SHEET_NAME = 'Bookings';
var BRAND = 'InstrumentCare';
var CONFIRM_WITHIN = '1–2 business days';

// Column header -> payload key (or special value). Sheet row 1 must contain these headers.
var COLUMNS = [
  ['Received (MT)', '_received'], ['Request ID', '_id'], ['Status', '_status'], ['Type', 'type'],
  ['Service', 'service_name'], ['Price quoted', 'price_quoted'], ['ZIP', 'zip'], ['Coverage', 'coverage'],
  ['Name', 'name'], ['Email', 'email'], ['Phone', 'phone'], ['Instrument details', 'instrument_details'],
  ['Window 1', 'window_1'], ['Window 2', 'window_2'], ['Window 3', 'window_3'], ['Customer notes', 'notes'],
  ['Heard about us', 'heard'], ['utm_source', 'utm_source'], ['utm_medium', 'utm_medium'], ['utm_campaign', 'utm_campaign'],
  ['utm_term', 'utm_term'], ['utm_content', 'utm_content'], ['gclid', 'gclid'], ['First referrer', 'first_referrer'],
  ['First landing page', 'first_landing_page'], ['Submit page', 'submit_page'], ['Client ID', 'client_id'],
  ['Test?', '_test'], ['Customer email sent', '_cust_email'],
  // Ops columns filled in by hand:
  ['Assigned technician', ''], ['Tech payout', ''], ['Confirmed time', ''], ['Final price', ''],
  ['Payment status', ''], ['Fulfilled date', ''], ['Customer rating (1-5)', ''], ['Internal notes', '']
];

function doGet() {
  return json_({ ok: true, service: BRAND + ' booking endpoint' });
}

function doPost(e) {
  var lock = LockService.getScriptLock();
  try {
    lock.waitLock(20000);
    var p = parse_(e);
    if (p.website) return json_({ ok: true, id: 'IC-X' });          // honeypot: pretend success
    var err = validate_(p);
    if (err) return json_({ ok: false, error: err });
    var res = record_(p);
    return json_({ ok: true, id: res.id });
  } catch (x) {
    console.error(x);
    return json_({ ok: false, error: 'Server error' });
  } finally {
    try { lock.releaseLock(); } catch (z) {}
  }
}

function parse_(e) {
  var p = {};
  if (e && e.postData && e.postData.contents) {
    try { p = JSON.parse(e.postData.contents); } catch (x) { p = {}; }
  }
  if (e && e.parameter) for (var k in e.parameter) if (p[k] === undefined) p[k] = e.parameter[k];
  for (var key in p) if (typeof p[key] === 'string') p[key] = p[key].slice(0, 2000);
  return p;
}

function validate_(p) {
  if (!p.name || !String(p.name).trim()) return 'Name is required';
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(String(p.email || '').trim())) return 'A valid email is required';
  if (p.type === 'booking') {
    if (['piano-tuning', 'violin-bow-rehair'].indexOf(p.service) < 0) return 'Unknown service';
    if (!/^\d{5}$/.test(String(p.zip || ''))) return 'ZIP is required';
    if (!p.window_1) return 'At least one preferred time is required';
  }
  return '';
}

function newId_() {
  var d = Utilities.formatDate(new Date(), 'America/Denver', 'yyMMdd');
  var r = Math.random().toString(36).slice(2, 6).toUpperCase();
  return 'IC-' + d + '-' + r;
}

function isTest_(p) {
  return p.test === true || /\bTEST\b/.test(String(p.name || '')) || /\bTEST\b/.test(String(p.notes || ''));
}

function record_(p) {
  var ss = SpreadsheetApp.getActiveSpreadsheet();
  var sh = ss.getSheetByName(SHEET_NAME) || ss.insertSheet(SHEET_NAME);
  if (sh.getLastRow() === 0) sh.appendRow(COLUMNS.map(function (c) { return c[0]; }));
  var headers = sh.getRange(1, 1, 1, sh.getLastColumn()).getValues()[0];
  var id = newId_(), test = isTest_(p);
  var special = {
    _received: Utilities.formatDate(new Date(), 'America/Denver', 'yyyy-MM-dd HH:mm:ss'),
    _id: id, _status: test ? 'TEST' : 'New', _test: test ? 'TEST' : '', _cust_email: ''
  };
  var sendCustomer = PropertiesService.getScriptProperties().getProperty('SEND_CUSTOMER_EMAIL') !== 'false';
  var mailOk = '';
  try { notifyOwner_(p, id, test); } catch (x) { console.error('owner mail', x); }
  if (sendCustomer) {
    try { confirmCustomer_(p, id); mailOk = 'yes'; } catch (x) { console.error('cust mail', x); mailOk = 'FAILED'; }
  } else { mailOk = 'off'; }
  special._cust_email = mailOk;
  var map = {}; COLUMNS.forEach(function (c) { map[c[0]] = c[1]; });
  var row = headers.map(function (h) {
    var k = map[h]; if (!k) return '';
    var v = k.charAt(0) === '_' ? special[k] : (p[k] === undefined ? '' : p[k]);
    v = String(v);
    return /^[=+\-@]/.test(v) ? "'" + v : v;   // block formula injection
  });
  sh.appendRow(row);
  return { id: id };
}

function props_() { return PropertiesService.getScriptProperties(); }
function ownerEmail_() { return props_().getProperty('NOTIFY_EMAIL') || Session.getEffectiveUser().getEmail(); }

function notifyOwner_(p, id, test) {
  var to = ownerEmail_(); if (!to) return;
  var lines = [
    (test ? '[TEST] ' : '') + 'New ' + (p.type || 'booking') + ' request ' + id, '',
    'Service: ' + (p.service_name || '') + '   Price quoted: ' + (p.price_quoted || ''),
    'ZIP: ' + (p.zip || '') + ' (' + (p.coverage || '') + ')',
    'Name: ' + p.name, 'Email: ' + p.email, 'Phone: ' + (p.phone || ''),
    'Instrument: ' + (p.instrument_details || ''),
    'Windows: ' + [p.window_1, p.window_2, p.window_3].filter(String).join(' / '),
    'Notes: ' + (p.notes || ''), 'Heard: ' + (p.heard || ''),
    'Source: ' + [p.utm_source, p.utm_medium, p.utm_campaign].filter(String).join(' / ') + '  referrer: ' + (p.first_referrer || 'direct'),
    '', 'Sheet: ' + SpreadsheetApp.getActiveSpreadsheet().getUrl(),
    '', 'Reminder: no technician is confirmed yet. Confirm a technician and time before taking any payment.'
  ];
  MailApp.sendEmail({ to: to, subject: (test ? '[TEST] ' : '') + BRAND + ' request ' + id + ': ' + (p.service_name || '') + ' ' + (p.zip || ''), body: lines.join('\n'), replyTo: p.email });
}

function confirmCustomer_(p, id) {
  var site = props_().getProperty('SITE_URL') || '';
  var first = String(p.name).trim().split(/\s+/)[0];
  var body;
  if (p.type === 'contact') {
    body = 'Hi ' + first + ',\n\nThanks for contacting ' + BRAND + '. We received your message (ref ' + id + ') and will reply within ' + CONFIRM_WITHIN + '.\n\n— ' + BRAND;
  } else {
    body = [
      'Hi ' + first + ',', '',
      'Thanks for your ' + BRAND + ' request. Here is what we received (reference ' + id + '):', '',
      'Service: ' + p.service_name, 'Price: ' + p.price_quoted + ' (not charged)',
      p.price_detail ? '  ' + p.price_detail : '',
      'ZIP: ' + p.zip,
      'Preferred times:', '  1. ' + (p.window_1 || ''), p.window_2 ? '  2. ' + p.window_2 : '', p.window_3 ? '  3. ' + p.window_3 : '', '',
      'What happens next:',
      '1. Within ' + CONFIRM_WITHIN + ' we will contact you with an independent local technician, a confirmed time and the final price, or let you know if we can\'t cover your request.',
      '2. Nothing has been charged. You are only charged after you accept the confirmed booking.',
      '3. Need to change or cancel? Just reply to this email. Cancelling before confirmation is always free.', '',
      'Services are performed by independent technicians; ' + BRAND + ' coordinates booking and customer support.',
      site ? 'Policies: ' + site + '/policies/' : '', '',
      '— ' + BRAND
    ].filter(function (l, i, a) { return l !== '' || a[i - 1] !== ''; }).join('\n');
  }
  var replyTo = props_().getProperty('REPLY_TO') || ownerEmail_();
  MailApp.sendEmail({ to: p.email, subject: BRAND + ': we received your request (' + id + ')', body: body, name: BRAND, replyTo: replyTo });
}

function json_(o) {
  return ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON);
}

/** Run once from the editor to authorize and send yourself a TEST row + emails. */
function selfTest() {
  var r = record_({ type: 'booking', service: 'piano-tuning', service_name: 'Piano tuning', price_quoted: '$149',
    zip: '84604', coverage: 'utah-county', name: 'TEST Apps Script', email: ownerEmail_(), phone: '000-000-0000',
    instrument_details: 'Piano: Upright | Last tuned: 1–2 years ago', window_1: 'test', notes: 'TEST from selfTest()', utm_source: 'selftest' });
  Logger.log('Wrote ' + r.id);
}
