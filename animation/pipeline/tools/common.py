"""Shared paths and helpers for the strip animation pipeline."""
import json
import os
import sys
from pathlib import Path

PIPE = Path(__file__).resolve().parent.parent
CFG = json.loads((PIPE / "config.json").read_text())


def p(key):
    return (PIPE / CFG[key]).resolve()


SITE = p("site_dir")
ANIM = SITE / CFG["anim_subdir"]
WORK = p("work_dir")


def strip_id(arg):
    s = str(arg).strip()
    if not s.isdigit():
        sys.exit(f"strip must be a number, got {arg!r}")
    return f"{int(s):02d}"


def work(nn):
    d = WORK / nn
    d.mkdir(parents=True, exist_ok=True)
    return d


def site_image(nn):
    """The image the page shows: comics/corrected/ (re-lettered art) when present, else enhanced/."""
    c = SITE / "corrected" / f"{nn}-enhanced.png"
    return c if c.exists() else SITE / "enhanced" / f"{nn}-enhanced.png"


def source_image(nn):
    """Corrected lettering wins over the site image when it exists."""
    c = p("corrected_dir") / f"{nn}-enhanced.png"
    return c if c.exists() else site_image(nn)


def load(path):
    return json.loads(Path(path).read_text())


def save(path, obj):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    tmp = Path(str(path) + ".tmp")
    tmp.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n")
    os.replace(tmp, path)


def lines_for(nn):
    d = load(p("dialogue"))
    return [l for l in d["lines"] if l["strip"] == nn]


def die(msg):
    print("ERROR:", msg, file=sys.stderr)
    sys.exit(1)
