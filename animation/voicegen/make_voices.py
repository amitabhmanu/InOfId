#!/usr/bin/env python3
"""Generate the comic's character voices with Indic Parler-TTS, on your own computer.

Reads dialogue.json (what each character says) and cast.json (each character's fixed
voice description and seed) from this folder, and writes one WAV per spoken line to
voices/NN-LL-speaker.wav plus voices/manifest.json. Upload the voices folder to the
project as animation/voices/ and the pipeline uses these clips instead of placeholders.

Examples (Windows, from this folder):
  python make_voices.py --model C:\\Users\\Amitabh\\indic-parler-tts --tokenizer C:\\Users\\Amitabh\\flan-t5-large --strips 11
  python make_voices.py --model ... --tokenizer ...            (every strip; skips clips already made)
  python make_voices.py --model ... --tokenizer ... --strips 11 --redo   (make strip 11 again)
  python make_voices.py --model ... --tokenizer ... --audition           (try the voices in auditions.json)
  python make_voices.py --model ... --tokenizer ... --audition --who specs,curly
"""
import argparse
import hashlib
import json
import time
import wave
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--model", required=True, help="folder with the indic-parler-tts download")
    ap.add_argument("--tokenizer", required=True, help="folder with the flan-t5-large tokenizer files")
    ap.add_argument("--strips", default="", help="comma-separated strip numbers, e.g. 11,17 (default: all)")
    ap.add_argument("--out", default=str(HERE / "voices"))
    ap.add_argument("--redo", action="store_true", help="remake clips that already exist")
    ap.add_argument("--audition", action="store_true",
                    help="render each candidate voice in auditions.json to <out>/audition/ instead of the strips")
    ap.add_argument("--who", default="", help="with --audition: comma-separated characters (default: all)")
    a = ap.parse_args()
    if a.audition:
        return audition(a)

    dialogue = json.loads((HERE / "dialogue.json").read_text(encoding="utf-8"))["lines"]
    cast = json.loads((HERE / "cast.json").read_text(encoding="utf-8"))["characters"]
    want = {f"{int(s):02d}" for s in a.strips.split(",") if s.strip()}
    out = Path(a.out)
    out.mkdir(exist_ok=True)
    mf_path = out / "manifest.json"
    manifest = json.loads(mf_path.read_text(encoding="utf-8")) if mf_path.exists() else {"clips": {}}

    jobs, per_strip = [], {}
    for line in dialogue:
        nn = line["strip"]
        idx = per_strip.get(nn, 0)  # index of the line within its strip, as the pipeline counts it
        per_strip[nn] = idx + 1
        if want and nn not in want or line["speaker"] == "caption":
            continue
        name = f"{nn}-{idx:02d}-{line['speaker']}.wav"
        if (out / name).exists() and not a.redo:
            continue
        jobs.append((name, nn, idx, line))
    if not jobs:
        print("Nothing to do: every requested clip already exists (use --redo to remake).")
        return

    say = loader(a)
    print(f"{len(jobs)} clips to make.")
    for i, (name, nn, idx, line) in enumerate(jobs, 1):
        voice = cast[line["speaker"]]["parler"]
        t0 = time.time()
        audio, sr = say(line.get("spoken", line["text"]), voice, out / name)
        manifest["clips"][name] = {
            "strip": nn, "line": idx, "speaker": line["speaker"], "text": line["text"],
            "voice": hashlib.sha1(json.dumps(voice, sort_keys=True).encode()).hexdigest()[:12],
            "seconds": round(len(audio) / sr, 2),
        }
        mf_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"[{i}/{len(jobs)}] {name}  {len(audio) / sr:.1f} s audio in {time.time() - t0:.0f} s")
    print(f"Done. Upload the folder {out} to the project as animation/voices/.")


def loader(a):
    """Load the model once; return say(text, voice, path) that writes a 16-bit WAV."""
    print("Loading Indic Parler-TTS (the first load takes a minute)...")
    import torch
    from parler_tts import ParlerTTSForConditionalGeneration
    from transformers import AutoTokenizer

    dev = "cuda:0" if torch.cuda.is_available() else "cpu"
    model = ParlerTTSForConditionalGeneration.from_pretrained(a.model).to(dev)
    tok = AutoTokenizer.from_pretrained(a.model)
    dtok = AutoTokenizer.from_pretrained(a.tokenizer)
    sr = model.config.sampling_rate
    print(f"Running on {dev}.")

    def say(text, voice, path):
        torch.manual_seed(int(voice["seed"]))
        d = dtok(voice["description"], return_tensors="pt").to(dev)
        p = tok(text, return_tensors="pt").to(dev)
        with torch.no_grad():
            gen = model.generate(input_ids=d.input_ids, attention_mask=d.attention_mask,
                                 prompt_input_ids=p.input_ids, prompt_attention_mask=p.attention_mask)
        audio = gen.cpu().float().numpy().squeeze()
        with wave.open(str(path), "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(sr)
            w.writeframes((audio.clip(-1, 1) * 32767).astype("<i2").tobytes())
        return audio, sr
    return say


def audition(a):
    aud = json.loads((HERE / "auditions.json").read_text(encoding="utf-8"))
    who = {w.strip() for w in a.who.split(",") if w.strip()}
    out = Path(a.out) / "audition"
    out.mkdir(parents=True, exist_ok=True)
    jobs = []
    for ch, c in aud["characters"].items():
        if who and ch not in who:
            continue
        for cand in c["candidates"]:
            name = f"{ch}-{cand['speaker'].lower()}.wav"
            if (out / name).exists() and not a.redo:
                continue
            voice = {"seed": cand["seed"], "description": f"{cand['description']} {aud['tail']}"}
            jobs.append((name, ch, cand["speaker"], c["line"], voice))
    if not jobs:
        print("Nothing to do: every audition clip already exists (use --redo to remake).")
        return
    say = loader(a)
    index_path = out / "index.json"
    index = json.loads(index_path.read_text(encoding="utf-8")) if index_path.exists() else {}
    for i, (name, ch, spk, text, voice) in enumerate(jobs, 1):
        t0 = time.time()
        audio, sr = say(text, voice, out / name)
        index[name] = {"character": ch, "speaker": spk, "text": text, **voice}
        index_path.write_text(json.dumps(index, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"[{i}/{len(jobs)}] {name}  {len(audio) / sr:.1f} s audio in {time.time() - t0:.0f} s")
    print(f"Done. Audition clips are in {out}.")


if __name__ == "__main__":
    main()
