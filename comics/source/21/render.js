const { chromium } = require('/opt/node22/lib/node_modules/playwright');
(async () => {
  const b = await chromium.launch({ executablePath: '/opt/pw-browsers/chromium' }).catch(()=>chromium.launch());
  const p = await b.newPage({ viewport: { width: 2170, height: 725 } });
  await p.goto('file://' + process.argv[2]); await p.waitForTimeout(400);
  await p.screenshot({ path: process.argv[3] }); await b.close();
})();
