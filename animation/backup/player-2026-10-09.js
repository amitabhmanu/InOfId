/*
 * Strip animation player for The Institute of Idiosyncrasies.
 *
 * Reads anim/manifest.json. For every strip listed there, waits until the strip has
 * been fully in view for about a second, then plays its anim/NN/script.json once over
 * the static image: camera moves between panels, bubbles fill in as lines are spoken,
 * cut-out parts move, effects run. It ends on the full strip exactly as drawn and fades
 * away. Strips without an animation are left untouched.
 *
 * No dependencies: Web Animations API, IntersectionObserver and Web Audio.
 */
(() => {
  'use strict';

  const BASE = new URL('anim/', document.currentScript ? new URL('..', document.currentScript.src) : document.baseURI);
  const DWELL_MS = 1000;
  const FADE_MS = 450;
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');

  let soundOn = true; // voices on unless the visitor muted them earlier
  try { soundOn = localStorage.getItem('iofi-sound') !== 'off'; } catch (e) { /* storage blocked */ }

  // Voices play through Web Audio: one context, unlocked by the visitor's first click or
  // tap (browsers, and pages embedded in frames, refuse sound before that).
  let audioCtx = null;
  const unlockAudio = () => {
    const AC = window.AudioContext || window.webkitAudioContext;
    if (!AC) return null;
    if (!audioCtx) audioCtx = new AC();
    if (audioCtx.state === 'suspended') audioCtx.resume().catch(() => {});
    return audioCtx;
  };
  ['pointerdown', 'keydown', 'touchend'].forEach((ev) => document.addEventListener(ev, unlockAudio, { capture: true, passive: true }));
  const opusOK = !!document.createElement('audio').canPlayType?.('audio/ogg; codecs="opus"');
  const buffers = new Map();
  const voiceBuffer = (href) => {
    if (!buffers.has(href)) {
      buffers.set(href, fetch(href)
        .then((r) => { if (!r.ok) throw new Error(`${href} ${r.status}`); return r.arrayBuffer(); })
        .then((data) => new Promise((ok, bad) => unlockAudio().decodeAudioData(data, ok, bad)))
        .catch((err) => { console.warn('voice clip failed', href, err); buffers.delete(href); return null; }));
    }
    return buffers.get(href);
  };

  const css = `
    .anim-host { position: relative; }
    .anim-host > img { display: block; }
    .anim-stage { position: absolute; inset: 0; overflow: hidden; background: #fffdf8; z-index: 2; }
    .anim-cam { position: absolute; inset: 0; transform-origin: 0 0; }
    .anim-cam > *, .anim-part > * { position: absolute; left: 0; top: 0; width: 100%; height: 100%; user-select: none; pointer-events: none; }
    .anim-fx { background: #000; opacity: 0; }
    .anim-fx.flash { background: #fff; }
    .anim-btn { position: absolute; z-index: 3; right: .5rem; bottom: .5rem; padding: .35rem .6rem; border: 1px solid #151310;
      background: rgba(255, 253, 248, .92); color: #151310; font: 700 .65rem/1 Arial, sans-serif; letter-spacing: .08em;
      text-transform: uppercase; cursor: pointer; opacity: 0; transition: opacity .2s; }
    .anim-host:hover .anim-btn, .anim-btn:focus-visible, figure[data-anim="done"] .anim-btn { opacity: 1; }
    figure[data-anim="playing"] .anim-btn, figure[data-anim="loading"] .anim-btn { opacity: 0; pointer-events: none; }
    .anim-sound[aria-pressed="true"] { color: #151310 !important; background: #f7f1e5 !important; }
    .anim-hint { position: absolute; z-index: 3; left: 50%; bottom: .6rem; transform: translateX(-50%); padding: .35rem .7rem;
      background: rgba(21, 19, 16, .85); color: #fffdf8; font: 700 .7rem/1.2 Arial, sans-serif; letter-spacing: .04em; border-radius: 3px; pointer-events: none; }
    .anim-caption { position: absolute; width: 1px; height: 1px; overflow: hidden; clip: rect(0 0 0 0); white-space: nowrap; }
  `;

  const pct = (v, total) => `${(v / total) * 100}%`;
  const scripts = new Map();

  function loadImage(src) {
    const img = new Image();
    img.decoding = 'async';
    img.src = src;
    return img.decode().then(() => img, () => img);
  }

  async function getScript(nn, entry) {
    if (!scripts.has(nn)) {
      const url = new URL(`${entry.script}?v=${entry.version}`, BASE);
      scripts.set(nn, fetch(url).then((r) => {
        if (!r.ok) throw new Error(`${url} ${r.status}`);
        return r.json();
      }));
    }
    return scripts.get(nn);
  }

  function cameraTransform(c, W, H) {
    if (c.full) return 'translate(0%, 0%) scale(1)';
    const [x0, y0, x1, y1] = c.box;
    const s = Math.max(1, Math.min(c.zoom || 1.3, Math.min(W / (x1 - x0), H / (y1 - y0)) * 1.15));
    const [cx, cy] = c.focus || [(x0 + x1) / 2, (y0 + y1) / 2];
    const tx = Math.min(0, Math.max(W - W * s, W / 2 - cx * s));
    const ty = Math.min(0, Math.max(H - H * s, H / 2 - cy * s));
    return `translate(${pct(tx, W)}, ${pct(ty, H)}) scale(${s.toFixed(4)})`;
  }

  function moveFrames(mv, W, H) {
    return mv.keyframes.map((k) => ({
      transform: `translate(${pct(k.x || 0, W)}, ${pct(k.y || 0, H)}) rotate(${k.rotate || 0}deg) scale(${k.scale ?? 1})`,
      ...(k.offset !== undefined ? { offset: k.offset } : {}),
    }));
  }

  function fxFrames(type, calm) {
    if (type === 'flash') return [{ opacity: 0 }, { opacity: 0.9, offset: 0.15 }, { opacity: 0 }];
    if (calm) return [{ opacity: 0 }, { opacity: 1, offset: 0.2 }, { opacity: 1, offset: 0.8 }, { opacity: 0 }];
    return [{ opacity: 0 }, { opacity: 0.95, offset: 0.06 }, { opacity: 0.2, offset: 0.1 }, { opacity: 1, offset: 0.16 },
      { opacity: 0.5, offset: 0.2 }, { opacity: 1, offset: 0.26 }, { opacity: 1, offset: 0.82 }, { opacity: 0 }];
  }

  // Without a voice clip, a mouth still moves at a talking pace.
  function fakeEnvelope(dur) {
    const n = Math.max(2, Math.round(dur * 20));
    return Array.from({ length: n }, (_, i) => {
      const t = i / 20;
      return +(Math.abs(Math.sin(2 * Math.PI * 2.3 * t)) * (0.6 + 0.4 * Math.sin(2 * Math.PI * 0.37 * t + 1))).toFixed(2);
    });
  }

  // Small looping gesture (sway, wave, tap, breathe, nod) over one spoken line, easing in
  // and back out to the drawn pose within that line.
  function idleFrames(idl, W, H) {
    const a = idl.amount ?? 2;
    const T = idl.until;
    const shape = {
      sway: (t) => `rotate(${(a * Math.sin(2 * Math.PI * t / 2.6)).toFixed(3)}deg)`,
      nod: (t) => `rotate(${(a * Math.sin(2 * Math.PI * t / 1.9)).toFixed(3)}deg)`,
      wave: (t) => `rotate(${(a * Math.sin(2 * Math.PI * t / 0.85)).toFixed(3)}deg)`,
      tap: (t) => { const p = (t % 0.8) / 0.8; return `rotate(${(p < 0.35 ? -a * Math.sin(Math.PI * p / 0.35) : 0).toFixed(3)}deg)`; },
      breathe: (t) => `scale(${(1 + (a / 100) * Math.sin(Math.PI * t / 1.6) ** 2).toFixed(4)})`,
    }[idl.motion];
    const frames = [];
    const steps = Math.max(2, Math.round(T * 20));
    for (let i = 0; i <= steps; i++) {
      const t = (i / steps) * T;
      const fade = Math.min(1, t / 0.3, (T - t) / 0.3);
      if (fade <= 0) { frames.push({ transform: 'none', offset: i / steps }); continue; }
      // scale the pose toward rest at the ends: blend by sampling at a shrunk amplitude
      frames.push({ transform: shape(t).replace(/(-?\d+\.\d+)(deg)/, (m, v, u) => `${(v * fade).toFixed(3)}${u}`)
        .replace(/scale\((\d+\.\d+)\)/, (m, v) => `scale(${(1 + (v - 1) * fade).toFixed(4)})`), offset: i / steps });
    }
    return frames;
  }

  class Run {
    constructor(fig, script, host) {
      this.fig = fig;
      this.s = script;
      this.host = host;
      this.anims = [];
      this.timers = [];
      this.audios = [];
      this.stopped = false;
    }

    async start() {
      const { s, host } = this;
      const [W, H] = s.size;
      const base = new URL(`${s.strip}/`, BASE);
      const url = (f) => new URL(`${f}?v=${s.version}`, base).href;
      const calm = reduced.matches;

      const imgs = {};
      await Promise.all(s.layers.map(async (l) => { imgs[l.id] = await loadImage(url(l.src)); }));
      if (soundOn) {
        s.beats.filter((b) => b.say?.audio).forEach((b) => voiceBuffer(url(opusOK || !b.say.audio_alt ? b.say.audio : b.say.audio_alt)));
      }
      if (this.stopped) return;

      const stage = document.createElement('div');
      stage.className = 'anim-stage';
      stage.setAttribute('aria-hidden', 'true');
      const cam = document.createElement('div');
      cam.className = 'anim-cam';
      stage.append(cam);
      const caption = document.createElement('div');
      caption.className = 'anim-caption';
      caption.setAttribute('aria-live', 'polite');
      this.stage = stage;
      this.caption = caption;

      // Plate and movers. Each mover is a full-size part wrapper so a child (a mouth on a
      // head) rides along with its parent's motion.
      const layerEl = {};
      for (const l of s.layers) {
        if (l.kind === 'text') continue; // text is revealed line by line below
        const img = imgs[l.id].cloneNode();
        img.alt = '';
        let el = img;
        if (l.kind === 'mover') {
          el = document.createElement('div');
          el.className = 'anim-part';
          el.append(img);
        }
        if (l.origin) el.style.transformOrigin = `${pct(l.origin[0], W)} ${pct(l.origin[1], H)}`;
        (l.parent && layerEl[l.parent] ? layerEl[l.parent] : cam).append(el);
        layerEl[l.id] = el;
      }

      const anim = (el, frames, at, dur, extra = {}) => {
        const a = el.animate(frames, { delay: at * 1000, duration: Math.max(1, dur * 1000), fill: 'both', easing: 'linear', ...extra });
        this.anims.push(a);
        return a;
      };

      // Camera: each move glides from where the previous one ended.
      let camFrom = 'translate(0%, 0%) scale(1)';
      // Bubble lines: each line is a slice of its text layer, wiped left to right while it is spoken.
      for (const b of s.beats) {
        if (b.camera && !calm) {
          const to = cameraTransform(b.camera, W, H);
          anim(cam, [{ transform: camFrom }, { transform: to }], b.at, b.camera.dur, { easing: 'cubic-bezier(.45,0,.25,1)', fill: 'forwards' });
          camFrom = to;
          // Back at the full view: drop the transform so the browser draws the layers
          // exactly as it draws the static image (no GPU resampling) before the fade.
          if (b.camera.full) this.later(b.at + b.camera.dur + 0.05, () => cam.getAnimations().forEach((a) => a.cancel()));
        } else if (b.say) {
          const total = b.say.lines.reduce((n, ln) => n + (ln.x1 - ln.x0), 0) || 1;
          const span = b.say.dur;
          let t = b.at;
          for (const ln of b.say.lines) {
            const el = imgs[b.say.layer].cloneNode();
            el.alt = '';
            cam.append(el);
            const top = pct(ln.y0, H); const bottom = pct(H - ln.y1, H); const left = pct(ln.x0, W);
            const d = span * ((ln.x1 - ln.x0) / total);
            anim(el, [
              { clipPath: `inset(${top} ${pct(W - ln.x0, W)} ${bottom} ${left})` },
              { clipPath: `inset(${top} ${pct(W - ln.x1, W)} ${bottom} ${left})` },
            ], t, d);
            t += d;
          }
          if (b.say.talk && !calm) {
            const env = b.say.env || fakeEnvelope(b.say.dur);
            const n = env.length;
            const mouth = layerEl[b.say.talk.mouth];
            const head = layerEl[b.say.talk.head];
            // Mouth and head move only while this line's words appear, and are back at rest
            // the moment the line is complete.
            const D = b.say.dur;
            if (mouth && n > 1) {
              const frames = env.map((e, i) => ({ transform: `scaleY(${(1 + 0.45 * e).toFixed(3)})`, offset: Math.min(1, (i / 20) / D) * 0.94 }));
              frames.push({ transform: 'scaleY(1)', offset: 1 });
              anim(mouth, frames, b.at, D, { composite: 'add' });
            }
            if (head && n > 1) {
              const frames = env.map((e, i) => {
                const r = 1.4 * Math.sin(2 * Math.PI * 0.9 * (i / 20)) * (0.35 + e);
                return { transform: `translateY(${pct(-2.5 * e, H)}) rotate(${r.toFixed(3)}deg)`, offset: Math.min(1, (i / 20) / D) * 0.9 };
              });
              frames.push({ transform: 'translateY(0%) rotate(0deg)', offset: 1 });
              anim(head, frames, b.at, D, { composite: 'add' });
            }
          }
          this.later(b.at, () => {
            caption.textContent = b.say.text;
            if (soundOn && b.say.audio && (!audioCtx || audioCtx.state !== 'running')) this.hint();
            if (soundOn && b.say.audio) {
              const href = url(opusOK || !b.say.audio_alt ? b.say.audio : b.say.audio_alt);
              voiceBuffer(href).then((buf) => {
                const ctx = unlockAudio();
                if (!buf || !ctx || this.stopped || !soundOn) return;
                const src = ctx.createBufferSource();
                src.buffer = buf;
                src.connect(ctx.destination);
                src.start();
                this.audios.push(src);
              });
            }
          });
        } else if (b.move && !calm) {
          const el = layerEl[`mover-${b.move.layer}`] || layerEl[b.move.layer]; // a part, or the plate itself
          if (el) anim(el, moveFrames(b.move, W, H), b.at, b.move.dur, { easing: b.move.easing || 'ease-in-out', composite: 'add' });
        } else if (b.effect) {
          const e = b.effect;
          if (e.type === 'shake') {
            if (!calm) {
              anim(stage, [{ transform: 'none' }, { transform: 'translate(-0.6%, 0.4%)' }, { transform: 'translate(0.5%, -0.5%)' },
                { transform: 'translate(-0.3%, 0.2%)' }, { transform: 'none' }], b.at, e.dur, { iterations: 1 });
            }
          } else {
            const fx = document.createElement('div');
            fx.className = `anim-fx ${e.type}`;
            if (e.box) {
              const [x0, y0, x1, y1] = e.box;
              Object.assign(fx.style, { left: pct(x0, W), top: pct(y0, H), width: pct(x1 - x0, W), height: pct(y1 - y0, H) });
            }
            cam.append(fx);
            anim(fx, fxFrames(e.type, calm), b.at, e.dur);
          }
        }
      }

      if (!calm) {
        for (const g of s.gestures || []) {
          const el = layerEl[g.layer];
          if (el && g.dur > 0.5) anim(el, idleFrames({ ...g, until: g.dur }, W, H), g.at, g.dur, { composite: 'add' });
        }
      }

      host.append(stage, caption);
      this.fig.dataset.anim = 'playing';
      this.fig.dispatchEvent(new CustomEvent('stripanim:start', { bubbles: true, detail: { strip: s.strip } }));
      this.later(s.duration, () => {
        this.fig._anim.pose?.('rest'); // under the stage, so the fade ends on the drawn strip
        const f = stage.animate([{ opacity: 1 }, { opacity: 0 }], { duration: FADE_MS, fill: 'forwards' });
        this.anims.push(f);
        f.finished.then(() => this.finish('done'), () => {});
      });
    }

    // Browsers keep sound off until the visitor clicks or taps; say so once on the strip.
    hint() {
      if (this.hinted || !this.stage) return;
      this.hinted = true;
      const h = document.createElement('div');
      h.className = 'anim-hint';
      h.textContent = '🔊 Click or tap anywhere to hear the voices';
      this.stage.append(h);
      const off = () => h.remove();
      document.addEventListener('pointerdown', off, { once: true, capture: true });
      this.later(4, off);
    }

    later(sec, fn) {
      this.timers.push(setTimeout(() => { if (!this.stopped) fn(); }, sec * 1000));
    }

    finish(state) {
      if (this.stopped) return;
      this.stopped = true;
      this.timers.forEach(clearTimeout);
      this.anims.forEach((a) => a.cancel());
      this.audios.forEach((a) => { try { a.stop(); } catch (e) { /* already ended */ } });
      this.stage?.remove();
      this.caption?.remove();
      this.fig.dataset.anim = state;
      this.fig.dispatchEvent(new CustomEvent('stripanim:end', { bubbles: true, detail: { strip: this.s.strip, state } }));
    }
  }

  function setup(manifest) {
    const style = document.createElement('style');
    style.textContent = css;
    document.head.append(style);

    const runs = new Map();
    const timers = new Map();

    const play = async (fig) => {
      if (runs.has(fig)) return;
      const { nn, entry, host } = fig._anim;
      fig.dataset.anim = 'loading';
      try {
        const run = new Run(fig, await getScript(nn, entry), host);
        runs.set(fig, run);
        fig.addEventListener('stripanim:end', () => runs.delete(fig), { once: true });
        await run.start();
      } catch (err) {
        console.warn(`strip ${nn}: animation unavailable`, err);
        runs.delete(fig);
        fig.dataset.anim = 'error';
      }
    };
    const stop = (fig) => {
      const run = runs.get(fig);
      if (run) run.finish(fig.dataset.played ? 'done' : 'idle');
    };

    const io = new IntersectionObserver((entries) => {
      for (const e of entries) {
        const fig = e.target;
        if (e.intersectionRatio >= 0.9) {
          // First visit, or back again after scrolling away: play (again).
          if ((!fig.dataset.played || fig._away) && !timers.has(fig)) {
            timers.set(fig, setTimeout(() => {
              timers.delete(fig);
              fig._away = false;
              fig.dataset.played = '1';
              play(fig);
            }, DWELL_MS));
          }
        } else {
          clearTimeout(timers.get(fig));
          timers.delete(fig);
          if (e.intersectionRatio < 0.6) { stop(fig); fig._away = true; }
          if (!e.isIntersecting) fig._anim.pose?.('start'); // out of sight: ready to walk in again
        }
      }
    }, { threshold: [0, 0.6, 0.9, 1] });

    let any = false;
    for (const fig of document.querySelectorAll('figure')) {
      const img = fig.querySelector('img');
      const m = img && (img.dataset.strip ? [0, img.dataset.strip] : img.getAttribute('src').match(/(\d{2})-enhanced\.png/));
      const entry = m && manifest.strips[m[1]];
      if (!entry) continue;
      any = true;
      const nn = m[1];
      if (entry.still) img.src = new URL(`${entry.still}?v=${entry.version}`, BASE).href;
      // A strip whose part walks in waits in its start pose, so playing begins without a jump.
      let pose = null;
      if (entry.start) {
        const srcs = { rest: entry.rest ? new URL(entry.rest, document.baseURI).href : img.src, start: new URL(`${entry.start}?v=${entry.version}`, BASE).href };
        new Image().src = srcs.rest;
        pose = (which) => { if (img.src !== srcs[which]) img.src = srcs[which]; };
        pose('start');
      }
      const host = document.createElement('div');
      host.className = 'anim-host';
      img.replaceWith(host);
      host.append(img);
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'anim-btn';
      btn.textContent = 'Replay';
      btn.setAttribute('aria-label', `Replay strip ${Number(nn)} animation`);
      btn.addEventListener('click', () => { stop(fig); pose?.('start'); play(fig); });
      host.append(btn);
      fig.dataset.strip = nn;
      fig.dataset.anim = 'idle';
      fig._anim = { nn, entry, host, pose };
      io.observe(fig);
    }

    if (any) {
      const sound = document.createElement('button');
      sound.type = 'button';
      sound.className = 'anim-sound';
      const paint = () => {
        sound.textContent = soundOn ? '🔊 Voices on' : '🔇 Voices muted';
        sound.title = soundOn ? 'Click to mute the voices' : 'Click to hear the voices';
        sound.setAttribute('aria-pressed', String(soundOn));
      };
      paint();
      sound.addEventListener('click', () => {
        soundOn = !soundOn;
        try { localStorage.setItem('iofi-sound', soundOn ? 'on' : 'off'); } catch (e) { /* storage blocked */ }
        paint();
        if (soundOn) unlockAudio();
        else runs.forEach((r) => r.audios.forEach((a) => { try { a.stop(); } catch (e) { /* already ended */ } }));
      });
      const controls = document.querySelector('.archive-controls');
      if (controls) controls.prepend(sound);
      else Object.assign(sound.style, { position: 'fixed', right: '1rem', bottom: '1rem', zIndex: 10 });
      if (!controls) document.body.append(sound);
    }
    window.stripAnimations = { play: (nn) => { const f = document.querySelector(`figure[data-strip="${nn}"]`); if (f) { stop(f); play(f); } } };
  }

  fetch(new URL('manifest.json', BASE), { cache: 'no-cache' })
    .then((r) => (r.ok ? r.json() : { strips: {} }))
    .then(setup)
    .catch((err) => console.warn('strip animations unavailable', err));
})();
