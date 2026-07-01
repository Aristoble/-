import('playwright').then(async ({ chromium }) => {
  const browser = await chromium.launch({ headless: true });
  const page = await browser.newPage({ viewport: { width: 1440, height: 1000 } });
  const errors = [];
  page.on('console', msg => { if (msg.type() === 'error') errors.push(msg.text()); });
  page.on('pageerror', err => errors.push(err.message));
  await page.goto('http://127.0.0.1:5178/', { waitUntil: 'networkidle' });
  await page.waitForTimeout(2000);
  await page.screenshot({ path: 'D:/aaa/codex work/engine-simulator/work/web-preview.png', fullPage: true });
  console.log(JSON.stringify({ errors }, null, 2));
  await browser.close();
}).catch(err => { console.error(err && err.stack || err); process.exit(1); });
