// Offline test of apps-script/Code.gs with mocked Google services. Run: node tools/test_apps_script.js
const fs = require('fs'), vm = require('vm');
const rows = [], mails = [];
const COLS = [];
const sheet = {
  getLastRow: () => rows.length, getLastColumn: () => (rows[0] || []).length,
  appendRow: r => rows.push(r),
  getRange: (r, c, nr, nc) => ({ getValues: () => [rows[0].slice(0, nc)] })
};
const ctx = {
  console, Math, Date, JSON, String, RegExp,
  LockService: { getScriptLock: () => ({ waitLock() {}, releaseLock() {} }) },
  SpreadsheetApp: { getActiveSpreadsheet: () => ({ getSheetByName: () => sheet, insertSheet: () => sheet, getUrl: () => 'https://sheet' }) },
  PropertiesService: { getScriptProperties: () => ({ getProperty: k => ({ SITE_URL: 'https://example.test' })[k] || null }) },
  Session: { getEffectiveUser: () => ({ getEmail: () => 'owner@example.test' }) },
  MailApp: { sendEmail: o => mails.push(o) },
  Utilities: { formatDate: (d, tz, f) => f === 'yyMMdd' ? '261130' : '2026-11-30 23:00:00' },
  ContentService: { createTextOutput: s => ({ s, setMimeType() { return JSON.parse(s); } }), MimeType: { JSON: 'json' } },
  Logger: { log: console.log }
};
vm.createContext(ctx);
vm.runInContext(fs.readFileSync(__dirname + '/../apps-script/Code.gs', 'utf8'), ctx);
const ok = (c, m) => { if (!c) { console.error('FAIL', m); process.exit(1); } console.log('ok -', m); };
const payload = { type: 'booking', service: 'piano-tuning', service_name: 'Piano tuning', price_quoted: '$149', zip: '84604', coverage: 'utah-county',
  name: 'TEST Customer', email: 'c@example.test', phone: '801', window_1: '2026-12-05 — Morning', notes: '=HYPERLINK("x")', utm_source: 'google' };
let r = ctx.doPost({ postData: { contents: JSON.stringify(payload) } });
ok(r.ok && /^IC-261130-/.test(r.id), 'booking accepted with id ' + r.id);
ok(rows.length === 2, 'header + 1 row written');
const h = rows[0], row = rows[1], col = n => row[h.indexOf(n)];
ok(col('Status') === 'TEST' && col('Test?') === 'TEST', 'TEST flagged');
ok(col('utm_source') === 'google', 'utm captured');
ok(col('Customer notes').startsWith("'="), 'formula injection neutralised');
ok(mails.length === 2 && mails[1].to === 'c@example.test' && mails[0].to === 'owner@example.test', 'owner + customer emails sent');
ok(/Nothing has been charged/.test(mails[1].body), 'customer email says nothing charged');
r = ctx.doPost({ postData: { contents: JSON.stringify({ ...payload, email: 'bad' }) } });
ok(!r.ok, 'invalid email rejected');
r = ctx.doPost({ postData: { contents: JSON.stringify({ ...payload, website: 'spam' }) } });
ok(r.ok && rows.length === 2, 'honeypot silently dropped');
r = ctx.doPost({ postData: { contents: JSON.stringify({ type: 'contact', service: 'contact', name: 'Jane', email: 'j@example.test', notes: 'hi' }) } });
ok(r.ok && rows.length === 3 && rows[2][h.indexOf('Status')] === 'New', 'contact message recorded as New');
console.log('\nHeaders:', JSON.stringify(h));
