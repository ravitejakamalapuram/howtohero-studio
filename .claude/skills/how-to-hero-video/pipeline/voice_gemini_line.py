#!/usr/bin/env python3
"""One English narration line with the expressive Gemini voice (format experiment arm E2, flow.json "experiment").
Usage: voice_gemini_line.py TEXT OUT.wav MODEL VOICE TEMPO
Reuses Anaadi's Gemini speech code (key rotation, daily limits shared with Anaadi by key and model). Exits 3 when
every key is spent for today, so the build run can leave the video for the next run."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'anaadi', 'tools'))
import voice_gemini as vg

text, out, model, voice, tempo = sys.argv[1:6]
vg.TEMPO = float(tempo)
try:
    if vg.take({'te': text}, out, model, voice) is None:
        sys.exit('no audio in the answer')
except vg.AllKeysSpent as e:
    print(e, file=sys.stderr)
    sys.exit(3)
