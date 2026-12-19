#!/usr/bin/env python3
"""Stage 6: play the published strip on the real page in headless Chromium and check it.

Serves the site locally, scrolls to the strip, turns sound on, and records: the delay
before playing, frames every ~0.5 s, the last frame before the fade, the page after,
console errors, failed requests and voice requests. Checks that the end frame and the
page afterwards match the static strip. Writes work/NN/verify/report.json and frames.png
(a contact sheet for review).

usage: verify.py NN [--mobile]
"""
import argparse
import functools
import http.server
import json
import os
import shutil
import socketserver
import subprocess
import threading
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from common import SITE, load, save, strip_id, work


def serve():
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(SITE))
    h.log_message = lambda *a: None
    srv = socketserver.ThreadingTCPServer(("127.0.0.1", 0), h)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


def diff(a, b):
    """Compare two screenshots after a small blur, so resampling of thin lines at small
    sizes doesn't count, but a missing word or a moved part does."""
    ia = Image.open(a).convert("L")
    r = min(2.0, max(1.0, 2170 / ia.width / 4))  # small renders resample thin lines more
    x = np.asarray(ia.filter(ImageFilter.GaussianBlur(r)), np.float32)
    y = np.asarray(Image.open(b).convert("L").resize(ia.size).filter(ImageFilter.GaussianBlur(r)), np.float32)
    # Sub-pixel offsets between the stage and the page image (fractional layout) are
    # invisible but light up every line edge; undo shifts of up to 1 px before comparing.
    import cv2
    (dx, dy), _ = cv2.phaseCorrelate(y, x)
    if abs(dx) <= 1 and abs(dy) <= 1:
        y = cv2.warpAffine(y, np.float32([[1, 0, dx], [0, 1, dy]]), (y.shape[1], y.shape[0]),
                           flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    d = np.abs(x - y)
    return {"mean": round(float(d.mean()), 3), "share_over_40": round(float((d > 40).mean()), 5)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("strip")
    ap.add_argument("--mobile", action="store_true")
    a = ap.parse_args()
    nn = strip_id(a.strip)
    out = work(nn) / ("verify-mobile" if a.mobile else "verify")
    shutil.rmtree(out, ignore_errors=True)
    srv = serve()
    url = f"http://127.0.0.1:{srv.server_address[1]}/index.html"
    vp = ["390", "844"] if a.mobile else ["1280", "900"]
    env = dict(os.environ)
    env["NODE_PATH"] = subprocess.run(["npm", "root", "-g"], capture_output=True, text=True).stdout.strip()
    subprocess.run(["node", str(Path(__file__).with_name("verify.cjs")), url, nn, str(out), *vp], env=env, timeout=180)
    srv.shutdown()
    r = load(out / "browser.json")
    problems = []
    if r.get("error"):
        problems.append(f"browser run failed: {r['error']}")
    if r.get("delay_ms") is not None and not 800 <= r["delay_ms"] <= 4000:
        problems.append(f"started after {r['delay_ms']} ms; expected about 1000 ms")
    if r.get("played_s") and abs(r["played_s"] - r["expected_s"]) > 2.5:
        problems.append(f"played {r['played_s']:.1f} s; script says {r['expected_s']} s")
    if r.get("final_state") != "done" or r.get("stage_left"):
        problems.append(f"did not end cleanly (state {r.get('final_state')}, stage left {r.get('stage_left')})")
    if r.get("console"):
        problems.append(f"console messages: {r['console'][:5]}")
    if r.get("failed"):
        problems.append(f"failed requests: {r['failed'][:5]}")
    g = r.get("geometry")
    if g and max(abs(p - q) for p, q in zip(g["img"], g["stage"])) > 1.5:
        problems.append(f"stage does not sit exactly on the strip: {g}")
    if r.get("replay") != "ok":
        problems.append(f"replay button: {r.get('replay')}")
    script = load(SITE / "anim" / nn / "script.json")
    voiced = sum(1 for b in script["beats"] if b.get("say", {}).get("audio"))
    if r.get("voices_played", 0) < voiced:
        problems.append(f"only {r.get('voices_played', 0)} of {voiced} voice clips actually played")
    for name in ("end", "after"):
        if (out / f"{name}.png").exists():
            d = diff(out / "static.png", out / f"{name}.png")
            r[f"{name}_vs_static"] = d
            if d["share_over_40"] > 0.004:  # after sub-pixel registration; a missing word is far more
                problems.append(f"{name} frame differs from the static strip: {d}")
        else:
            problems.append(f"no {name} frame captured")
    r["problems"] = problems
    r["ok"] = not problems
    save(out / "report.json", r)

    shots = ["static.png"] + [f["file"] for f in r.get("frames", [])] + [x for x in ("end.png", "after.png") if (out / x).exists()]
    labels = ["static"] + [f"t={f['t']}s" for f in r.get("frames", [])] + ["end (pre-fade)", "after"][: len(shots) - 1 - len(r.get("frames", []))]
    ims = [Image.open(out / s).convert("RGB") for s in shots if (out / s).exists()]
    if ims:
        tw = 640
        th = int(ims[0].height * tw / ims[0].width)
        cols = 3
        rows = (len(ims) + cols - 1) // cols
        sheet = Image.new("RGB", (cols * tw, rows * (th + 18)), "white")
        d = ImageDraw.Draw(sheet)
        for i, (im, lab) in enumerate(zip(ims, labels)):
            x, y = (i % cols) * tw, (i // cols) * (th + 18)
            sheet.paste(im.resize((tw, th)), (x, y + 18))
            d.text((x + 4, y + 3), lab, fill="black")
        sheet.save(out / "frames.png")
    print(json.dumps({k: r.get(k) for k in ("ok", "problems", "delay_ms", "expected_s", "played_s", "voices_played",
                                            "end_vs_static", "after_vs_static", "replay")}, indent=1))
    print(f"frames: {out}/frames.png")


if __name__ == "__main__":
    main()
