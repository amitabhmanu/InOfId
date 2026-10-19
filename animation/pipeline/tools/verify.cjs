// Plays one strip's animation in headless Chromium on the real page and records what happens.
// usage: node verify.cjs <url> <strip> <outDir> [width height]
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

(async () => {
  const [url, nn, out, w = '1280', h = '900'] = process.argv.slice(2);
  fs.mkdirSync(out, { recursive: true });
  const report = { strip: nn, viewport: [+w, +h], console: [], failed: [], audio: [], frames: [] };
  const browser = await chromium.launch(); // normal autoplay rules, like a visitor's browser
  const page = await browser.newPage({ viewport: { width: +w, height: +h } });
  await page.addInitScript(() => {
    const start = AudioBufferSourceNode.prototype.start;
    AudioBufferSourceNode.prototype.start = function (...a) { window.__voices = (window.__voices || 0) + 1; return start.apply(this, a); };
  });
  page.on('console', (m) => { if (['error', 'warning'].includes(m.type())) report.console.push(`${m.type()}: ${m.text()}`); });
  page.on('pageerror', (e) => report.console.push(`pageerror: ${e.message}`));
  page.on('requestfailed', (r) => report.failed.push(`${r.url()} ${r.failure()?.errorText}`));
  page.on('response', (r) => {
    if (r.status() >= 400) report.failed.push(`${r.url()} ${r.status()}`);
    if (/\.(ogg|mp3|opus)(\?|$)/.test(r.url())) report.audio.push(`${r.url().split('/').slice(-2).join('/')} ${r.status()}`);
  });
  try {
    await page.goto(url, { waitUntil: 'load' });
    const sel = `figure[data-strip="${nn}"]`;
    await page.waitForSelector(sel, { timeout: 8000 });
    // Voices are on by default; a click anywhere is the gesture browsers need before sound.
    await page.locator('h1').click();
    const sound = page.locator('.anim-sound');
    if (await sound.count()) report.sound_button = await sound.textContent();
    await page.evaluate((s) => {
      const fig = document.querySelector(s);
      const a = fig.closest('.archive');
      if (a) { a.style.scrollBehavior = 'auto'; a.style.scrollSnapType = 'none'; a.scrollLeft = fig.offsetLeft - a.offsetLeft; }
      fig.scrollIntoView({ block: 'center', inline: 'nearest' });
    }, sel);
    const host = page.locator(`${sel} .anim-host`);
    const t0 = Date.now();
    // The reference is the strip as drawn, even when the page waits in a start pose.
    const swap = (which) => page.evaluate(async ([q, w]) => {
      const f = document.querySelector(q); if (!f._anim?.pose) return;
      f._anim.pose(w); await f.querySelector('.anim-host > img').decode();
    }, [sel, which]);
    await swap('rest');
    await host.screenshot({ path: path.join(out, 'static.png') });
    await swap('start');
    const s = await page.waitForFunction((q) => document.querySelector(q).dataset.anim === 'playing' && document.querySelector(q).dataset.anim, sel, { timeout: 15000, polling: 20 });
    report.delay_ms = Date.now() - t0;
    const geo = await page.evaluate((q) => {
      const f = document.querySelector(q); const i = f.querySelector('.anim-host > img').getBoundingClientRect();
      const st = f.querySelector('.anim-stage').getBoundingClientRect();
      return { img: [i.x, i.y, i.width, i.height], stage: [st.x, st.y, st.width, st.height] };
    }, sel);
    report.geometry = geo;
    const manifest = await page.evaluate(() => fetch('anim/manifest.json').then((r) => r.json()));
    const dur = manifest.strips[nn].duration;
    report.expected_s = dur;
    const t1 = Date.now();
    let k = 0; let endShot = false;
    while ((await page.locator(sel).getAttribute('data-anim')) === 'playing' && Date.now() - t1 < (dur + 8) * 1000) {
      const el = (Date.now() - t1) / 1000;
      if (!endShot && el >= dur - 0.45) {
        endShot = true;
        await host.screenshot({ path: path.join(out, 'end.png') });
        report.end_at = el;
      } else if (el < dur - 0.6) {
        const f = `frame-${String(k++).padStart(2, '0')}.png`;
        await host.screenshot({ path: path.join(out, f) });
        report.frames.push({ file: f, t: +el.toFixed(2) });
      }
      await page.waitForTimeout(el < dur - 1.2 ? 450 : 60);
    }
    report.played_s = (Date.now() - t1) / 1000;
    report.voices_played = await page.evaluate(() => window.__voices || 0);
    report.final_state = await page.locator(sel).getAttribute('data-anim');
    report.stage_left = await page.locator(`${sel} .anim-stage`).count();
    await page.addStyleTag({ content: '.anim-btn { visibility: hidden !important; }' }).then(async (h) => {
      await host.screenshot({ path: path.join(out, 'after.png') });
      await h.evaluate((el) => el.remove());
    });
    // Replay button restarts it
    await page.locator(`${sel} .anim-btn`).click();
    await page.waitForFunction((q) => document.querySelector(q).dataset.anim === 'playing', sel, { timeout: 8000 }).then(() => { report.replay = 'ok'; }, () => { report.replay = 'did not start'; });
  } catch (e) {
    report.error = String(e);
  }
  await browser.close();
  fs.writeFileSync(path.join(out, 'browser.json'), JSON.stringify(report, null, 2));
})();
