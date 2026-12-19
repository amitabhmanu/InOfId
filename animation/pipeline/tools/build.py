#!/usr/bin/env python3
"""Stage 5: turn plan + layers + voices into the strip's timed script and publish it to the site.

Publishes to <site>/anim/NN/ (WebP layers, Opus voices, script.json) and registers the
strip in <site>/anim/manifest.json, which the page's player reads. Only this strip's
folder and manifest entry are replaced.

usage: build.py NN
"""
import filecmp
import shutil
import subprocess
import sys
import time

from PIL import Image

from common import SITE, ANIM, die, load, save, site_image, strip_id, work

CAM_DUR = 0.8      # camera glide between panels
SAY_GAP = 0.35     # breath after a line
END_HOLD = 1.0     # full view held before the stage fades


def envelope(path, rate=20):
    """Loudness of a voice clip, `rate` values per second scaled 0..1, to drive mouths and heads."""
    import numpy as np
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-ac", "1", "-ar", "8000", "-f", "s16le", "-"],
                         capture_output=True, check=True).stdout
    x = np.frombuffer(raw, "<i2").astype(np.float32) / 32768
    n = 8000 // rate
    frames = x[: len(x) // n * n].reshape(-1, n)
    rms = np.sqrt((frames ** 2).mean(1)) if len(frames) else np.zeros(1)
    top = np.percentile(rms, 95) or 1
    e = np.clip(rms / top, 0, 1)
    e = np.convolve(e, [0.25, 0.5, 0.25], mode="same")
    return [round(float(v), 2) for v in e]


def reading_time(text):
    return round(0.6 + 0.055 * len(text), 2)


def main():
    if len(sys.argv) != 2:
        die(__doc__)
    nn = strip_id(sys.argv[1])
    wd = work(nn)
    for f in ("plan.json", "layers.json", "lines.json"):
        if not (wd / f).exists():
            die(f"missing {wd / f}; run the earlier stages first")
    plan, layers, lines = load(wd / "plan.json"), load(wd / "layers.json"), load(wd / "lines.json")
    voices = load(wd / "voices.json") if (wd / "voices.json").exists() else {}
    text_layer = {l["bubble"]: l for l in layers["layers"] if l["kind"] == "text"}
    bubbles = {b["id"]: b for b in plan["bubbles"]}

    out = ANIM / nn
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)

    files = []
    for l in layers["layers"]:
        im = Image.open(wd / "layers" / l["file"])
        name = l["file"].replace(".png", ".webp")
        if l["kind"] == "plate":
            im.convert("RGB").save(out / name, "WEBP", quality=88, method=6)
        else:
            im.save(out / name, "WEBP", quality=90, alpha_quality=100, method=6)
        entry = {"id": l["id"], "kind": l["kind"], "src": name}
        if l["kind"] == "mover":  # moves pivot on the plan's pivot (neck, wrist, top of a mouth)
            entry["origin"] = l["pivot"]
            entry["role"] = l["role"]
            if l.get("parent"):
                entry["parent"] = l["parent"]
        files.append(entry)

    beats, gestures, t = [], [], 0.0
    seq = list(plan["sequence"])
    if not seq[-1].get("camera", {}).get("full"):
        seq.append({"camera": {"full": True}})
    for s in seq:
        if "camera" in s:
            c = dict(s["camera"])
            c.setdefault("dur", CAM_DUR)
            if not c.get("full"):
                c["box"] = plan["panels"][c["panel"]]
                c.setdefault("zoom", 1.3)
            beats.append({"at": round(t, 3), "camera": c})
            t += c["dur"]
        elif "say" in s:
            bid = s["say"]
            line = lines[bubbles[bid]["line"]]
            v = voices.get(bid)
            dur = v["dur"] if v else reading_time(line["text"])
            tl = text_layer[bid]
            say = {"bubble": bid, "layer": tl["id"], "who": line["speaker"], "text": line["text"],
                   "dur": dur, "lines": tl["lines"]}
            if v:
                # Ogg Opus first; MP3 copy for browsers without Opus (older Safari).
                # .ogg/.mp3 names because static hosts and artifact viewers serve those types.
                stem = v["file"].rsplit(".", 1)[0]
                shutil.copyfile(wd / "audio" / v["file"], out / f"{stem}.ogg")
                say["audio"] = f"{stem}.ogg"
                alt = f"{stem}.mp3"
                subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(wd / "audio" / v["file"]), "-c:a", "libmp3lame",
                                "-b:a", "64k", str(out / alt)], check=True)
                say["audio_alt"] = alt
            if v:
                say["env"] = envelope(wd / "audio" / v["file"])
            if bubbles[bid].get("talk"):
                say["talk"] = {k: f"mover-{m}" for k, m in bubbles[bid]["talk"].items()}
            beats.append({"at": round(t, 3), "say": say})
            for mv in s.get("moves", []):  # a gesture stays inside its line
                mv = dict(mv)
                st = min(mv.get("at", 0), max(0, dur - 0.4))
                mv["dur"] = round(min(mv["dur"], dur - st), 3)
                beats.append({"at": round(t + st, 3), "move": mv})
            for g in plan.get("gestures", []):
                if bid in g["during"]:
                    gestures.append({"layer": f"mover-{g['layer']}", "motion": g["motion"],
                                     "amount": g.get("amount", 2), "at": round(t, 3), "dur": dur})
            t += dur + SAY_GAP
        elif "move" in s:
            beats.append({"at": round(t, 3), "move": s["move"]})
            t += s["move"]["dur"]
        elif "effect" in s:
            e = dict(s["effect"])
            if "panel" in e:
                e["box"] = plan["panels"][e["panel"]]
            beats.append({"at": round(t, 3), "effect": e})
            t += e["dur"]
        elif "wait" in s:
            t += s["wait"]
    duration = round(t + END_HOLD, 2)

    said = {b["say"]["bubble"] for b in beats if "say" in b}
    if said != set(bubbles):
        die(f"bubbles never revealed: {sorted(set(bubbles) - said)}")

    version = time.strftime("%Y%m%d%H%M%S")
    entry = {"script": f"{nn}/script.json", "duration": duration, "version": version}
    src = wd / "source.png"
    if not filecmp.cmp(src, site_image(nn), shallow=False):
        shutil.copyfile(src, out / "still.png")
        entry["still"] = f"{nn}/still.png"
    # A part that walks in starts away from where it is drawn. The page shows this start
    # pose before playing, so the animation does not open with the part jumping back.
    first = {}
    for b in beats:
        if "move" in b and b["move"]["layer"] not in first:
            first[b["move"]["layer"]] = b["move"]["keyframes"][0]
    ids = {l["id"] for l in layers["layers"]}
    shifts = {(k if k in ids else f"mover-{k}"): (round(f.get("x", 0)), round(f.get("y", 0))) for k, f in first.items()
              if round(f.get("x", 0)) or round(f.get("y", 0))}
    if shifts:
        pose = Image.new("RGBA", tuple(layers["size"]), (255, 255, 255, 255))
        for l in layers["layers"]:
            im = Image.open(wd / "layers" / l["file"]).convert("RGBA")
            dx, dy = shifts.get(l["id"], (0, 0))
            layer = Image.new("RGBA", pose.size, (0, 0, 0, 0))
            layer.paste(im, (dx, dy))
            pose = Image.alpha_composite(pose, layer)
        pose.convert("RGB").save(out / "start.webp", "WEBP", quality=90, method=6)
        entry["start"] = f"{nn}/start.webp"
        entry["rest"] = site_image(nn).relative_to(SITE).as_posix()  # the drawn strip, relative to the page
    script = {"strip": nn, "gestures": gestures, "version": version, "size": layers["size"], "panels": plan["panels"],
              "layers": files, "beats": beats, "duration": duration,
              "voice_engine": sorted({v["engine"] for v in voices.values()}) or ["none"]}
    save(out / "script.json", script)

    mf = ANIM / "manifest.json"
    import fcntl  # several strips may build at once; one manifest writer at a time
    with open(ANIM / ".manifest.lock", "w") as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        manifest = load(mf) if mf.exists() else {"version": 1, "strips": {}}
        manifest["strips"][nn] = entry
        manifest["strips"] = dict(sorted(manifest["strips"].items()))
        save(mf, manifest)
    size = sum(f.stat().st_size for f in out.iterdir()) // 1024
    print(f"strip {nn}: {len(beats)} beats, {duration} s, {size} KB in {out}")
    print(f"manifest now lists: {', '.join(manifest['strips'])}")


if __name__ == "__main__":
    main()
