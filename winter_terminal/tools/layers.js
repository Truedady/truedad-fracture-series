const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 2000, height: 1125 }, deviceScaleFactor: 1.28 });
  await p.goto('file://' + path.join(__dirname, 'terminal.html'), { waitUntil: 'networkidle' });
  await p.evaluate(() => document.fonts.ready);
  await p.screenshot({ path: 'comp/full.png' });
  await p.addStyleTag({ content: 'body{background:transparent!important} body>*:not(.head){display:none!important}' });
  await p.screenshot({ path: 'comp/header.png', omitBackground: true });
  await b.close();
})();
