// Local e2e harness: serves the site under /instrumentcare/ and runs the real Code.gs (mocked Google services) at /api.
const http = require('http'), fs = require('fs'), path = require('path'), vm = require('vm');
const SITE = require('path').resolve(__dirname, '../..');
const rows = [], mails = [];
const sheet = { getLastRow: () => rows.length, getLastColumn: () => (rows[0] || []).length, appendRow: r => rows.push(r), getRange: (a,b,c,n) => ({ getValues: () => [rows[0].slice(0, n)] }) };
const ctx = { console, Math, Date, JSON, String, RegExp,
  LockService: { getScriptLock: () => ({ waitLock() {}, releaseLock() {} }) },
  SpreadsheetApp: { getActiveSpreadsheet: () => ({ getSheetByName: () => sheet, insertSheet: () => sheet, getUrl: () => 'https://docs.google.com/spreadsheets/d/1AVT3sbv7tZXt8tvS04IlIRDSbuf7f0ElKlmzXawsaUI/edit' }) },
  PropertiesService: { getScriptProperties: () => ({ getProperty: k => ({ SITE_URL: 'https://nick-vanslooten.github.io/instrumentcare' })[k] || null }) },
  Session: { getEffectiveUser: () => ({ getEmail: () => 'owner@example.test' }) },
  MailApp: { sendEmail: o => mails.push(o) },
  Utilities: { formatDate: (d, tz, f) => { const s = new Date(d.getTime() - 7*3600e3).toISOString(); return f === 'yyMMdd' ? s.slice(2,4)+s.slice(5,7)+s.slice(8,10) : s.slice(0,19).replace('T',' '); } },
  ContentService: { createTextOutput: s => ({ s, setMimeType() { return this; } }), MimeType: { JSON: 'json' } } };
vm.createContext(ctx);
vm.runInContext(fs.readFileSync(SITE + '/apps-script/Code.gs', 'utf8'), ctx);
const types = { '.html': 'text/html', '.css': 'text/css', '.js': 'application/javascript', '.xml': 'application/xml', '.txt': 'text/plain' };
http.createServer((req, res) => {
  const u = new URL(req.url, 'http://x');
  if (u.pathname === '/api' && req.method === 'POST') {
    let b = ''; req.on('data', d => b += d); req.on('end', () => {
      const out = ctx.doPost({ postData: { contents: b } });
      res.writeHead(200, { 'Content-Type': 'application/json', 'Access-Control-Allow-Origin': '*' }); res.end(out.s);
    }); return;
  }
  if (u.pathname === '/dump') { res.writeHead(200, {'Content-Type':'application/json'}); return res.end(JSON.stringify({ rows, mails }, null, 2)); }
  let p = u.pathname.replace(/^\/instrumentcare/, '') || '/';
  if (p.endsWith('/')) p += 'index.html';
  let file = path.join(SITE, p);
  if (p === '/assets/js/config.js') {
    const c = fs.readFileSync(file, 'utf8').replace('"formEndpoint": ""', '"formEndpoint": "http://localhost:8765/api"');
    res.writeHead(200, { 'Content-Type': types['.js'] }); return res.end(c);
  }
  fs.readFile(file, (e, d) => { if (e) { res.writeHead(404); return res.end('nf'); } res.writeHead(200, { 'Content-Type': types[path.extname(file)] || 'application/octet-stream' }); res.end(d); });
}).listen(8765, () => console.log('listening 8765'));
