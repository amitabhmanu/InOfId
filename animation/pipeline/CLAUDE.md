# Strip animation pipeline

This folder is a Claude Code project that turns one comic strip of *The Institute of
Idiosyncrasies* into a short motion-comic animation and publishes it to the comic's page.
Run it from this folder with `/animate-strip NN` in Claude Code, or headless with
`bash animate.sh NN` (no prompts; the run log goes to `work/run-NN.jsonl`).

Run one tool per Bash call (`python3 tools/x.py NN`), not chains with `&&`, so each call
matches the pipeline's allowed commands.

Design: the Claude Doc "Animated Strips: Solution Design". Everything is free and open source.

## Where things are

| What | Path (from this folder) |
|---|---|
| The page | `../../comics/index.html` (loads `anim/player.js`) |
| Published animations | `../../comics/anim/NN/` + `anim/manifest.json` |
| Dialogue (the text voices speak) | `../dialogue.json` |
| Cast: voices per speaker | `../cast.json` |
| Uploaded voice clips | `../voices/NN-LL-speaker.wav` + `manifest.json` |
| Strips with corrected lettering | `../corrected/NN-enhanced.png` (used instead of the site image when present) |
| Scratch per strip | `work/NN/` |

Never modify `../../comics/enhanced/`, the original JPGs, `../dialogue.json` or
`../cast.json` from this pipeline. Publishing only replaces `anim/NN/` and that strip's
manifest entry.

## Stages (all `python3 tools/<x>.py NN`)

1. `prepare.py` copies the strip to `work/NN/source.png`, writes `lines.json` (the strip's
   dialogue, indexed), `detect.json` (candidate panels and text blocks) and `overlay.png`.
2. **Plan** (the `beat-planner` agent) writes `work/NN/plan.json`. `validate.py NN` checks it.
3. `cut.py` makes `layers/plate.png`, `layers/text-<bubble>.png`, `layers/mover-<id>.png`,
   `layers.json`, `preview.png`, and a recomposition check (plate + layers vs. source).
4. `voices.py` speaks each bubble in its speaker's voice from `cast.json` into
   `audio/*.opus` + `voices.json`. For each line it uses, in order: a clip uploaded to
   `../voices/` (made with `../voicegen/make_voices.py` on a computer that can run
   Indic Parler-TTS), Indic Parler-TTS here if it can load, else eSpeak NG placeholders.
5. `build.py` computes the timeline, converts layers to WebP and publishes to the site.
6. `verify.py` plays it on the real page in headless Chromium (`--mobile` for a phone
   viewport) and writes `verify/report.json` and `verify/frames.png`.

`crop.py NN x0 y0 x1 y1 [--layer name]` zooms into an area with a 50 px coordinate grid.

## plan.json format

All coordinates are the strip's own pixels (`detect.json` → `size`, normally 2170 x 725).

```json
{
  "strip": "11",
  "panels": [[x0, y0, x1, y1], ...],              // reading order
  "bubbles": [
    {"id": "b1", "line": 0, "boxes": [[x0, y0, x1, y1]],
     "talk": {"head": "specs1-head", "mouth": "specs1-mouth"}}
  ],
  "movers": [
    {"id": "specs1-head", "role": "head", "pivot": [380, 300], "polygon": [[x, y], ...]},
    {"id": "specs1-mouth", "role": "mouth", "parent": "specs1-head", "polygon": [[x, y], ...]},
    {"id": "specs2-hand", "role": "hand", "pivot": [930, 600], "polygon": [[x, y], ...]}
  ],
  "gestures": [
    {"layer": "specs2-hand", "motion": "wave", "amount": 6, "during": ["b1"]}
  ],
  "sequence": [
    {"camera": {"panel": 0, "zoom": 1.25}},
    {"say": "b1", "moves": [{"layer": "specs2-hand", "at": 0.3, "dur": 0.8,
                              "keyframes": [{"y": 10}, {"y": -4}, {"y": 0}]}]},
    {"effect": {"type": "lights-out", "panel": 2, "dur": 2.5}},
    {"wait": 0.4},
    {"camera": {"full": true}}
  ]
}
```

- **bubbles**: one per dialogue line (`line` indexes `lines.json`). `boxes` enclose that
  line's lettering only. A letter counts when its whole stroke lies inside a box (3 px
  slack), so art that crosses a box edge is never cut. Use several boxes when the
  lettering wraps around art. Every line in `lines.json` needs exactly one bubble, and
  every bubble is said exactly once.
- **movers** are cut-out parts that move. The strip should feel alive: give every
  speaking character a `head` and a `mouth`, and add one or two gesture parts (a `hand`,
  `arm`, `foot`, `leg`) where the drawing has them. Up to 8 movers. Fields:
  - `polygon` hugs the part with 2 to 4 px of margin. The hole a top-level part leaves is
    inpainted, so keep parts tight and motions small.
  - `role`: head, mouth, hand, arm, foot, leg, body or prop.
  - `pivot` [x, y]: what it turns around. Head: the base of the neck. Hand: the wrist.
    Arm: the shoulder or elbow. Foot: the heel. Mouth: defaults to the top centre of the mouth.
  - `parent`: a mouth (or eye, glasses) belongs to its head and rides along with it.
    A mouth polygon is just the mouth line(s) with a few px of face around them.
- **talk** on a bubble: while that line appears, the head bobs and the mouth opens and
  closes with the voice's loudness, back at rest when the line is complete.
- **gestures**: a small looping motion of one part that plays only while the listed
  bubbles' lines are appearing (usually the speaker's own lines), easing in and back to the
  drawn pose within each line. `motion` / max `amount`: `sway` 4 (deg), `nod` 5, `wave` 12
  (a hand), `tap` 10 (a foot), `breathe` 3 (% scale, a body). Use small amounts; this is a
  hand-drawn strip, not a cartoon.
- **Characters move only while their own words appear.** Talk, gestures and moves are all
  confined to a line's `say`; nothing moves between lines or after the last one.
- **moves** (in a `say` or as a step) are one-off gestures: offsets `x`, `y` (px),
  `rotate` (deg), `scale`, optional `offset` (0..1); the **last keyframe must be the drawn
  position** (all zero / scale 1).
- **sequence** runs in order; `say` lasts as long as its voice clip and runs its `moves`
  alongside. Camera steps glide 0.8 s (`dur` to change); `zoom` 1..3, `focus: [x, y]`
  optional. Effects: `lights-out` (panel goes dark with a flicker, then lights return),
  `flash`, `shake`; `dur` up to 6 s. A final `{"camera": {"full": true}}` is added if missing.
- Speech sets most of the length. Keep camera moves, waits and effects lean (about 3 s
  in total beyond the voices). The animation must end on the strip exactly as drawn.

## Voice rules

Voices say the corrected text from `dialogue.json` word for word. Character style shows in
delivery (set in `cast.json`), never in rewritten dialogue. `caption` lines get no voice.
