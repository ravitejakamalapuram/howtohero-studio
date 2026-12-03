#!/usr/bin/env python3
"""One English narration line with the expressive Gemini voice (format experiment arm E2, flow.json "experiment").
Usage: voice_gemini_line.py TEXT OUT.wav MODEL VOICE TEMPO
Reuses Anaadi's Gemini speech code (key rotation). Google counts the free daily takes per key and model, so these
lines use up Anaadi's takes too; the spent-key note is kept next to ANAADI_VOICE_QUEUE (a local file when the shared
folder is not mounted, which only costs one extra refused call per spent key). Exits 3 when every key is spent for
today, so the build run can leave the video for the next run, and 1 on two bad takes (too long or no audio)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'anaadi', 'tools'))
import voice_gemini as vg

text, out, model, voice, tempo = sys.argv[1:6]
vg.TEMPO = float(tempo)
try:
    # the same guard as Anaadi's record(): a take far longer than the text is a runaway read, so try once more
    for _ in range(2):
        d = vg.take({'te': text}, out, model, voice)
        if d and d <= 3 + len(text) * 0.17:
            break
    else:
        sys.exit(f'two bad takes (too long or no audio) for: {text}')
except vg.AllKeysSpent as e:
    print(e, file=sys.stderr)
    sys.exit(3)
