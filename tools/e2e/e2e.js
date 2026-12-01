const puppeteer = require('puppeteer-core');
const OUT = process.env.OUT || '/tmp';
const BASE = process.argv[2] || 'http://localhost:8765/instrumentcare/';
(async () => {
  const b = await puppeteer.launch({ executablePath: '/usr/bin/google-chrome', headless: 'new', args: ['--no-sandbox'] });
  const pg = await b.newPage();
  const errs = []; pg.on('pageerror', e => errs.push(e.message)); pg.on('console', m => { if (m.type() === 'error') errs.push(m.text()); });
  await pg.setViewport({ width: 390, height: 844, deviceScaleFactor: 2, isMobile: true, hasTouch: true });
  for (const [p, n] of [['', 'home'], ['piano-tuning-utah-county/', 'piano'], ['violin-bow-rehair-utah-county/', 'bow'], ['faq/', 'faq'], ['policies/', 'policies'], ['contact/', 'contact']]) {
    await pg.goto(BASE + p, { waitUntil: 'networkidle0' });
    await pg.screenshot({ path: `${OUT}/mobile-${n}.png`, fullPage: true });
  }
  // Submit a TEST booking on the piano landing page with UTM params
  await pg.goto(BASE + 'piano-tuning-utah-county/?utm_source=e2e-test&utm_medium=test&utm_campaign=launch-qa', { waitUntil: 'networkidle0' });
  await pg.type('#zip', '84604');
  await pg.select('#piano_type', 'Upright / console / spinet');
  await pg.select('#last_tuned', '2–5 years ago');
  const d = n => { const x = new Date(Date.now() + n * 864e5); return x.toISOString().slice(0, 10); };
  for (const [i, off, t] of [[1, 3, 'Morning (8am–12pm)'], [2, 4, 'Evening (4–7pm)'], [3, 6, 'Any time that day']]) {
    await pg.$eval(`#w${i}_date`, (el, v) => { el.value = v; el.dispatchEvent(new Event('change', { bubbles: true })); }, d(off));
    await pg.select(`#w${i}_time`, t);
  }
  await pg.type('#name', 'TEST Launch QA');
  await pg.type('#email', 'test@example.com');
  await pg.type('#phone', '(801) 555-0100');
  await pg.type('#notes', 'TEST submission by Grok Bot during launch QA - ignore');
  const zipMsg = await pg.$eval('#zip-msg', e => e.textContent);
  const price = await pg.$eval('#price-amount', e => e.textContent);
  const detail = await pg.$eval('#price-detail', e => e.textContent);
  console.log('zip msg:', zipMsg); console.log('price:', price, '|', detail);
  await pg.$eval('#book', e => e.scrollIntoView());
  await pg.screenshot({ path: `${OUT}/mobile-form-filled.png`, fullPage: true });
  await pg.$eval('#submit-btn', e => e.scrollIntoView({block:'center'})); await new Promise(r=>setTimeout(r,500)); await Promise.all([pg.waitForNavigation({ waitUntil: 'networkidle0' }), pg.click('#submit-btn')]);
  console.log('landed:', pg.url());
  await pg.screenshot({ path: `${OUT}/mobile-confirmation.png`, fullPage: true });
  console.log('conf id:', await pg.$eval('#conf-id', e => e.textContent));
  // out-of-area ZIP + bow price logic
  await pg.goto(BASE + 'violin-bow-rehair-utah-county/', { waitUntil: 'networkidle0' });
  await pg.type('#zip', '84101');
  console.log('SLC zip msg:', await pg.$eval('#zip-msg', e => e.textContent));
  await pg.select('#bow_count', '2');
  console.log('bow x2 price:', await pg.$eval('#price-amount', e => e.textContent));
  await pg.select('#bow_instrument', 'Cello');
  console.log('cello price:', await pg.$eval('#price-amount', e => e.textContent));
  await pg.setViewport({ width: 1366, height: 900 });
  await pg.goto(BASE, { waitUntil: 'networkidle0' });
  await pg.screenshot({ path: `${OUT}/desktop-home.png`, fullPage: true });
  await pg.goto(BASE + 'piano-tuning-utah-county/', { waitUntil: 'networkidle0' });
  await pg.screenshot({ path: `${OUT}/desktop-piano.png`, fullPage: false });
  console.log('errors:', JSON.stringify(errs));
  await b.close();
})().catch(e => { console.error(e); process.exit(1); });
