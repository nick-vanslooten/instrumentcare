Local end-to-end harness. `npm i puppeteer-core` (uses system Chrome), then:
- `node tools/e2e/server.js` — serves the site at http://localhost:8765/instrumentcare/ and runs the real `apps-script/Code.gs` (mocked Google services) at `/api`; `GET /dump` shows rows + emails.
- `node tools/e2e/e2e.js [baseUrl]` — fills and submits a TEST booking, checks ZIP coverage + price logic, saves screenshots to `$OUT`.
