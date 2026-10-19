---
description: Animate one comic strip end to end and publish it to the page
argument-hint: <strip number, e.g. 11>
allowed-tools: Bash(python3 tools/*), Bash(node *), Read, Write, Edit, Glob, Task
---

You are the orchestrator for animating strip **$ARGUMENTS** (two digits, e.g. 07). Follow
`CLAUDE.md`. Work from this folder. Run each stage, check its output, and only move on
when it is right. Do not change anything outside `work/`, except what `build.py` publishes.

1. **Prepare**: `python3 tools/prepare.py $ARGUMENTS`. Stop with a clear message if the strip
   has no image or no dialogue lines.
2. **Plan and cut**: launch the `beat-planner` agent with the strip number. When it returns,
   confirm `python3 tools/validate.py $ARGUMENTS` passes and Read `work/<NN>/preview.png`
   yourself. If letters remain on the plate, art leaked into a text layer, or the
   recomposition check reports more than ~200 pixels over 40, send the planner back with
   the specific fix (at most 2 rounds), then re-run `cut.py`.
3. **Voices**: `python3 tools/voices.py $ARGUMENTS`. Note which engine each line used. Any
   eSpeak NG line is a timing placeholder: say so in the final report, and that it is
   replaced by uploading that line's clip from `../voicegen/make_voices.py` to `../voices/`.
4. **Publish**: `python3 tools/build.py $ARGUMENTS`.
5. **Verify**: `python3 tools/verify.py $ARGUMENTS` and `python3 tools/verify.py $ARGUMENTS --mobile`.
   Then launch the `animation-reviewer` agent. On FAIL, apply its fixes (plan changes go
   through the planner or a direct edit of plan.json, then cut, build, verify again), at
   most 2 rounds.
6. **Report** in under 15 lines: what was published (`anim/<NN>/`, duration, size), the
   voice engine, verify results for desktop and mobile, the reviewer's verdict, and
   anything left for a human (voices to regenerate, a judgement call on a mover).
