#!/usr/bin/env python3
"""Stage 4: speak every bubble of work/NN/plan.json in its character's fixed voice.

Engines (config.json "voice_engine", or --engine):
  files   clips made by animation/voicegen/make_voices.py on another computer and
          uploaded to animation/voices/ (NN-LL-speaker.wav + manifest.json). Used
          per line when a clip exists and its text matches dialogue.json.
  parler  Indic Parler-TTS (Apache 2.0), the designed voice. Needs `pip install
          git+https://github.com/huggingface/parler-tts` and access to huggingface.co.
          Each character's description and seed come from cast.json, so a voice is
          identical in every strip.
  espeak  eSpeak NG (GPL), offline fallback with per-character pitch, speed and
          voice from cast.json. Robotic; use it to test timing, not for release.
  auto    files for each line that has one, else parler when it can load, else espeak.

Writes work/NN/audio/<bubble>.opus and work/NN/voices.json ({bubble: {file, dur, engine}}).

usage: voices.py NN [--engine files|parler|espeak|auto] [--only b1,b2]
"""
import argparse
import ctypes
import subprocess
import tempfile
import wave
from pathlib import Path

import numpy as np

from common import CFG, die, load, p, save, strip_id, work

# ---------- eSpeak NG ----------
_espeak = None


def espeak_say(text, v):
    global _espeak
    import espeakng_loader as el
    if _espeak is None:
        lib = ctypes.CDLL(el.get_library_path())
        lib.espeak_Initialize.restype = ctypes.c_int
        sr = lib.espeak_Initialize(2, 0, str(Path(el.get_data_path()).parent).encode(), 0)  # synchronous
        if sr <= 0:
            die("eSpeak NG failed to initialise")
        cb_t = ctypes.CFUNCTYPE(ctypes.c_int, ctypes.POINTER(ctypes.c_short), ctypes.c_int, ctypes.c_void_p)
        buf = []

        def cb(wav, n, _ev):
            if n > 0:
                buf.append(np.ctypeslib.as_array(wav, (n,)).copy())
            return 0

        cbf = cb_t(cb)
        lib.espeak_SetSynthCallback(cbf)
        _espeak = (lib, sr, buf, cbf)
    lib, sr, buf, _ = _espeak
    buf.clear()
    if lib.espeak_SetVoiceByName(v.get("voice", "en").encode()) != 0:
        die(f"eSpeak NG has no voice {v.get('voice')!r}")
    for param, key, default in ((1, "rate", 165), (3, "pitch", 50), (4, "range", 50)):
        lib.espeak_SetParameter(param, int(v.get(key, default)), 0)
    t = text.encode() + b"\0"
    lib.espeak_Synth(t, len(t), 0, 0, 0, 0, None, None)
    lib.espeak_Synchronize()
    return (np.concatenate(buf) if buf else np.zeros(1, np.int16)).astype(np.float32) / 32768, sr


# ---------- Indic Parler-TTS ----------
_parler = None


def parler_load():
    global _parler
    if _parler is None:
        import torch
        from parler_tts import ParlerTTSForConditionalGeneration
        from transformers import AutoTokenizer
        # A local folder (config "parler_model") avoids needing huggingface.co at run time.
        mid = CFG.get("parler_model", "ai4bharat/indic-parler-tts")
        if not mid.startswith("ai4bharat/"):
            mid = str(p("parler_model"))
        dev = "cuda:0" if torch.cuda.is_available() else "cpu"
        model = ParlerTTSForConditionalGeneration.from_pretrained(mid).to(dev)
        desc = CFG.get("parler_desc_tokenizer")
        desc = str(p("parler_desc_tokenizer")) if desc else model.config.text_encoder._name_or_path
        _parler = (torch, model, AutoTokenizer.from_pretrained(mid), AutoTokenizer.from_pretrained(desc), dev)
    return _parler


def parler_say(text, v):
    torch, model, tok, dtok, dev = parler_load()
    torch.manual_seed(int(v.get("seed", 0)))
    d = dtok(v["description"], return_tensors="pt").to(dev)
    t = tok(text, return_tensors="pt").to(dev)
    out = model.generate(input_ids=d.input_ids, attention_mask=d.attention_mask,
                         prompt_input_ids=t.input_ids, prompt_attention_mask=t.attention_mask)
    return out.cpu().numpy().squeeze().astype(np.float32), model.config.sampling_rate


def clip_for(nn, line_idx, text):
    """An uploaded clip for this line, if there is one whose text still matches."""
    d = p("voice_files") if "voice_files" in CFG else None
    if not d or not d.exists():
        return None
    hits = sorted(d.glob(f"{nn}-{line_idx:02d}-*.wav"))
    if not hits:
        return None
    mf = d / "manifest.json"
    meta = load(mf)["clips"].get(hits[0].name, {}) if mf.exists() else {}
    if meta.get("text", text) != text:
        print(f"  note: {hits[0].name} was made for different text; not using it")
        return None
    with wave.open(str(hits[0])) as w:
        sr, n, sw = w.getframerate(), w.getnframes(), w.getsampwidth()
        raw = w.readframes(n)
    if sw != 2:
        die(f"{hits[0].name}: expected 16-bit WAV")
    return np.frombuffer(raw, "<i2").astype(np.float32) / 32768, sr


def pick_engine(want):
    if want in ("parler", "auto"):
        try:
            parler_load()
            return "parler"
        except Exception as e:  # noqa: BLE001
            if want == "parler":
                die(f"Indic Parler-TTS could not load: {e}")
            print(f"note: Indic Parler-TTS unavailable ({type(e).__name__}: {str(e)[:120]}); using eSpeak NG")
    return "espeak"


def write_opus(audio, sr, out, lufs=-18):
    """Trim silence at both ends, normalise loudness, encode Opus; return duration in s."""
    with tempfile.TemporaryDirectory() as td:
        raw = Path(td) / "raw.wav"
        with wave.open(str(raw), "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(sr)
            w.writeframes((np.clip(audio, -1, 1) * 32767).astype(np.int16).tobytes())
        clean = Path(td) / "clean.wav"
        trim = "silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.05"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(raw), "-af",
                        f"{trim},areverse,{trim},areverse,loudnorm=I={lufs}:TP=-2,aresample=48000",
                        "-ac", "1", str(clean)], check=True)
        with wave.open(str(clean)) as w:
            dur = w.getnframes() / w.getframerate()
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(clean), "-c:a", "libopus", "-b:a", "40k",
                        "-application", "voip", str(out)], check=True)
    return round(dur, 3)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("strip")
    ap.add_argument("--engine", default=CFG.get("voice_engine", "auto"), choices=["auto", "files", "parler", "espeak"])
    ap.add_argument("--only", default="")
    a = ap.parse_args()
    nn = strip_id(a.strip)
    wd = work(nn)
    plan, lines, cast = load(wd / "plan.json"), load(wd / "lines.json"), load(p("cast"))
    fallback = None  # the synthesis engine, loaded only if some line has no uploaded clip
    only = set(filter(None, a.only.split(",")))
    vj = wd / "voices.json"
    voices = load(vj) if vj.exists() else {}
    (wd / "audio").mkdir(exist_ok=True)
    for b in plan["bubbles"]:
        if only and b["id"] not in only:
            continue
        line = lines[b["line"]]
        who = line["speaker"]
        if who == "caption":
            voices.pop(b["id"], None)
            print(f"  {b['id']}: caption, no voice")
            continue
        c = cast["characters"].get(who) or die(f"speaker {who!r} is not in cast.json")
        text = b.get("spoken", line["text"])
        if b.get("sfx"):  # a sound instead of a voice, e.g. a snore (animation/sfx/make_sfx.py)
            with wave.open(str(p("voice_files").parent / "sfx" / f"{b['sfx']}.wav")) as w:
                sr = w.getframerate()
                audio = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768
            out = wd / "audio" / f"{b['id']}.opus"
            dur = write_opus(audio, sr, out, b.get("lufs", -18))  # a background sound sits below the voices
            voices[b["id"]] = {"file": out.name, "dur": dur, "engine": "sfx", "speaker": who, "text": text}
            print(f"  {b['id']}: {b['sfx']} sound, {dur:.2f} s")
            continue
        got = clip_for(nn, b["line"], text) if a.engine in ("auto", "files") and "spoken" not in b else None
        if got:
            engine, (audio, sr) = "files", got
        elif a.engine == "files":
            die(f"no uploaded clip for strip {nn} line {b['line']} ({who}: {text[:40]}...)")
        else:
            fallback = fallback or pick_engine(a.engine)
            engine = fallback
            audio, sr = (parler_say if engine == "parler" else espeak_say)(text, c[engine])
        out = wd / "audio" / f"{b['id']}.opus"
        dur = write_opus(audio, sr, out)
        voices[b["id"]] = {"file": out.name, "dur": dur, "engine": engine, "speaker": who, "text": text}
        print(f"  {b['id']}: {who}, {dur:.2f} s, {engine}")
    save(vj, voices)
    print(f"wrote {wd}/audio/ and voices.json")


if __name__ == "__main__":
    main()
