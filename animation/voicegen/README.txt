Make the comic's voices on your computer (Indic Parler-TTS)
===========================================================

1. Unzip this folder anywhere, e.g. C:\Users\Amitabh\voicegen

2. Install the Python packages (once). In a Command Prompt:

   pip install torch
   pip install "parler-tts @ https://github.com/huggingface/parler-tts/archive/refs/heads/main.zip"

   (If you have an NVIDIA graphics card, install torch from https://pytorch.org
   instead; it makes generation much faster. Without one it still works, just slower.)

3. Make strip 11's voices first, to hear them:

   cd C:\Users\Amitabh\voicegen
   python make_voices.py --model C:\Users\Amitabh\indic-parler-tts --tokenizer C:\Users\Amitabh\flan-t5-large --strips 11

   Listen to the WAV files in the voices folder.

4. Then everything else (it skips clips that already exist):

   python make_voices.py --model C:\Users\Amitabh\indic-parler-tts --tokenizer C:\Users\Amitabh\flan-t5-large

5. Upload the voices folder (WAVs + manifest.json) to the project chat.

To change a voice, edit that character's "description" or "seed" in cast.json and
run with --strips N --redo for the strips they appear in.

Auditions (trying voices before choosing)
-----------------------------------------
auditions.json lists candidate voices per character, each built on one of the
model's named Indian speakers. This renders one sample line per candidate to
voices\audition\<character>-<speaker>.wav (plus index.json):

   python make_voices.py --model C:\Users\Amitabh\indic-parler-tts --tokenizer C:\Users\Amitabh\flan-t5-large --audition
   python make_voices.py ... --audition --who specs,curly    (only some characters)
