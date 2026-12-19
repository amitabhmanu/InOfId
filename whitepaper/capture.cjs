// usage: node capture.cjs <url> <strip> <palette> <outDir> <fps>
const { chromium } = require('/opt/node-tools/node_modules/playwright');
const fs = require('fs'); const path = require('path');
(async () => {
  const [url, nn, pal, out, fps = '12'] = process.argv.slice(2);
  fs.mkdirSync(out, { recursive: true });
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1500, height: 1000 } });
  await page.addInitScript((pal) => {
    try { localStorage.setItem('iofi-palette', pal); localStorage.setItem('iofi-sound', 'off'); } catch (e) {}
    const st = window.setTimeout;
    window.__held = [];
    window.setTimeout = function (fn, ms, ...a) {
      if (typeof fn === 'function' && /this\.stopped/.test(fn.toString())) { window.__held.push(ms); return 0; }
      return st.call(this, fn, ms, ...a);
    };
  }, pal);
  page.on('pageerror', (e) => console.log('pageerror', e.message));
  await page.goto(url, { waitUntil: 'load' });
  const sel = `figure[data-strip="${nn}"]`;
  await page.waitForSelector(sel);
  await page.addStyleTag({ content: '.anim-caption,.anim-hint,.anim-btn,.anim-sound{display:none!important} *{scroll-behavior:auto!important}' });
  // static "before": the original ink drawing, rest pose
  await page.evaluate((s) => {
    const fig = document.querySelector(s); const a = fig.closest('.archive');
    if (a) { a.style.scrollSnapType = 'none'; a.scrollLeft = fig.offsetLeft - a.offsetLeft; }
    fig.scrollIntoView({ block: 'center' });
  }, sel);
  await page.waitForFunction((q) => document.querySelector(q).dataset.anim === 'playing', sel, { timeout: 20000, polling: 'raf' });
  const dur = await page.evaluate(() => { const A = document.getAnimations(); A.forEach((a) => a.pause()); return Math.max(...window.__held) / 1000; });
  console.log('held timers', await page.evaluate(() => window.__held), 'dur', dur);
  const host = page.locator(`${sel} .anim-host`);
  const n = Math.round(dur * +fps);
  for (let k = 0; k <= n; k++) {
    const t = (k / +fps) * 1000;
    await page.evaluate((t) => { document.getAnimations().forEach((a) => { a.currentTime = t; }); }, t);
    await page.evaluate(() => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r))));
    await host.screenshot({ path: path.join(out, `f${String(k).padStart(4, '0')}.png`) });
  }
  await browser.close();
})();
