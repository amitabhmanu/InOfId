#!/usr/bin/env python3
"""Check work/NN/plan.json against the plan format in CLAUDE.md.

usage: validate.py NN     (prints problems, exits 1 if any)
"""
import sys

EFFECTS = {"lights-out", "shake", "flash"}
ROLES = {"head", "mouth", "hand", "arm", "foot", "leg", "body", "prop"}
IDLE = {"sway": 4, "wave": 12, "tap": 10, "breathe": 3, "nod": 5}  # motion: max amount
STEP_KEYS = {"camera", "say", "move", "effect", "wait"}


def _box(b, w, h):
    return (isinstance(b, list) and len(b) == 4 and all(isinstance(v, (int, float)) for v in b)
            and 0 <= b[0] < b[2] <= w and 0 <= b[1] < b[3] <= h)


def _move(mv, movers, where, errs):
    if mv.get("layer") not in movers:
        errs.append(f"{where}: move layer {mv.get('layer')!r} is not a mover id")
    kf = mv.get("keyframes")
    if not isinstance(kf, list) or len(kf) < 2:
        errs.append(f"{where}: move needs at least 2 keyframes")
        return
    last = kf[-1]
    if any(abs(last.get(k, 0)) > 1e-6 for k in ("x", "y", "rotate")) or abs(last.get("scale", 1) - 1) > 1e-6:
        errs.append(f"{where}: last keyframe must be the drawn position (x 0, y 0, rotate 0, scale 1)")
    if not 0 < mv.get("dur", 0) <= 10:
        errs.append(f"{where}: move dur must be between 0 and 10 s")


def validate_plan(plan, w, h, lines):
    errs = []
    panels = plan.get("panels", [])
    if not panels or not all(_box(b, w, h) for b in panels):
        errs.append("panels must be a non-empty list of [x0,y0,x1,y1] inside the strip")
    bubbles = plan.get("bubbles", [])
    ids = [b.get("id") for b in bubbles]
    if len(set(ids)) != len(ids):
        errs.append("bubble ids must be unique")
    used_lines = []
    for b in bubbles:
        if not b.get("boxes") or not all(_box(x, w, h) for x in b["boxes"]):
            errs.append(f"bubble {b.get('id')}: boxes must be [[x0,y0,x1,y1], ...] inside the strip")
        if not isinstance(b.get("line"), int) or not 0 <= b["line"] < len(lines):
            errs.append(f"bubble {b.get('id')}: line must index lines.json (0..{len(lines) - 1})")
        else:
            used_lines.append(b["line"])
    missing = sorted(set(range(len(lines))) - set(used_lines))
    if missing:
        errs.append(f"dialogue lines {missing} have no bubble")
    movers = {m.get("id") for m in plan.get("movers", [])}
    for m in plan.get("movers", []):
        poly = m.get("polygon")
        if not isinstance(poly, list) or len(poly) < 3 or not all(
                isinstance(p, list) and len(p) == 2 and 0 <= p[0] <= w and 0 <= p[1] <= h for p in poly):
            errs.append(f"mover {m.get('id')}: polygon must be 3+ [x,y] points inside the strip")
    mv_by = {m.get("id"): m for m in plan.get("movers", [])}
    if len(plan.get("movers", [])) > 8:
        errs.append("at most 8 movers")
    for m in plan.get("movers", []):
        if m.get("role") and m["role"] not in ROLES:
            errs.append(f"mover {m.get('id')}: role must be one of {sorted(ROLES)}")
        pv = m.get("pivot")
        if pv is not None and not (isinstance(pv, list) and len(pv) == 2 and 0 <= pv[0] <= w and 0 <= pv[1] <= h):
            errs.append(f"mover {m.get('id')}: pivot must be [x, y] inside the strip")
        if "parent" in m:
            par = mv_by.get(m["parent"])
            if not par or par is m or "parent" in par:
                errs.append(f"mover {m.get('id')}: parent must be another top-level mover id")
    for b in bubbles:
        t = b.get("talk")
        if t is None:
            continue
        if not isinstance(t, dict) or not set(t) <= {"head", "mouth"} or not t:
            errs.append(f"bubble {b.get('id')}: talk is {{\"head\": mover id, \"mouth\": mover id}}")
            continue
        for k, v in t.items():
            if v not in movers:
                errs.append(f"bubble {b.get('id')}: talk {k} {v!r} is not a mover id")
    if plan.get("idle"):
        errs.append("idle is replaced by gestures (each with during: [bubble ids])")
    for i, g in enumerate(plan.get("gestures", [])):
        where = f"gestures[{i}]"
        if g.get("layer") not in movers:
            errs.append(f"{where}: layer {g.get('layer')!r} is not a mover id")
        if g.get("motion") not in IDLE:
            errs.append(f"{where}: motion must be one of {sorted(IDLE)}")
        elif not 0 < g.get("amount", 1) <= IDLE[g["motion"]]:
            errs.append(f"{where}: amount for {g['motion']} must be 0..{IDLE[g['motion']]}")
        if not g.get("during") or not set(g["during"]) <= set(ids):
            errs.append(f"{where}: during must list the bubble ids whose lines it plays over")
    said = []
    seq = plan.get("sequence", [])
    if not seq:
        errs.append("sequence is empty")
    for i, s in enumerate(seq):
        where = f"sequence[{i}]"
        keys = set(s) & STEP_KEYS
        if len(keys) != 1:
            errs.append(f"{where}: each step has exactly one of {sorted(STEP_KEYS)}")
            continue
        k = keys.pop()
        v = s[k]
        if k == "camera":
            if not v.get("full") and not (isinstance(v.get("panel"), int) and 0 <= v["panel"] < len(panels)):
                errs.append(f"{where}: camera needs full: true or a valid panel index")
            if not 1 <= v.get("zoom", 1.3) <= 3:
                errs.append(f"{where}: camera zoom must be 1..3")
        elif k == "say":
            if v not in ids:
                errs.append(f"{where}: say {v!r} is not a bubble id")
            said.append(v)
            for j, mv in enumerate(s.get("moves", [])):
                _move(mv, movers, f"{where}.moves[{j}]", errs)
        elif k == "move":
            _move(v, movers, where, errs)
        elif k == "effect":
            if v.get("type") not in EFFECTS:
                errs.append(f"{where}: effect type must be one of {sorted(EFFECTS)}")
            if "panel" in v and not (isinstance(v["panel"], int) and 0 <= v["panel"] < len(panels)):
                errs.append(f"{where}: effect panel is not a valid panel index")
            if not 0 < v.get("dur", 0) <= 6:
                errs.append(f"{where}: effect dur must be between 0 and 6 s")
        elif k == "wait":
            if not isinstance(v, (int, float)) or not 0 < v <= 5:
                errs.append(f"{where}: wait must be 0..5 s")
    for b in ids:
        if said.count(b) != 1:
            errs.append(f"bubble {b} must be said exactly once (said {said.count(b)} times)")
    return errs


if __name__ == "__main__":
    from PIL import Image

    from common import load, strip_id, work

    nn = strip_id(sys.argv[1])
    wd = work(nn)
    w, h = Image.open(wd / "source.png").size
    e = validate_plan(load(wd / "plan.json"), w, h, load(wd / "lines.json"))
    print("\n".join(e) if e else "plan.json is valid")
    sys.exit(1 if e else 0)
