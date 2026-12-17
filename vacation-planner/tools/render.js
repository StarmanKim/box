const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
(async () => {
  const dir = path.join(__dirname, 'svg'), out = path.join(__dirname, 'png');
  fs.mkdirSync(out, { recursive: true });
  const jobs = JSON.parse(fs.readFileSync(path.join(dir, 'jobs.json')));
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 1 });
  for (const j of jobs) {
    const svg = fs.readFileSync(path.join(dir, j.name + '.svg'), 'utf8');
    await page.setContent(`<html><body style="margin:0;background:transparent">${svg}</body></html>`);
    await page.screenshot({ path: path.join(out, j.name + '.png'), omitBackground: j.transparent, clip: { x: 0, y: 0, width: 1920, height: 1080 } });
  }
  await browser.close();
  console.log('rendered', jobs.length);
})();
