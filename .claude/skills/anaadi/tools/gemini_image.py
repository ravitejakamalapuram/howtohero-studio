#!/usr/bin/env python3
"""Make one image with the Gemini API instead of the Gemini web app.

Usage: gemini_image.py OUT.png "prompt" [--ref ref.png ...] [--model M] [--aspect 9:16] [--size 1K]

--ref attaches reference images (character sheets), so the new frame keeps our designs.
Keys come from voice_gemini.keys() (proxy key first, then GEMINI_API_KEYS). Image models have no free
quota (tested 5 Dec 2026: limit 0), so a key only works once billing is on for its project; a key that
answers "limit: 0" is skipped, and when every key does, this exits and the browser route stays the fallback.
"""
import argparse, base64, json, mimetypes, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import voice_gemini as vg

MODEL = 'gemini-3.1-flash-image'


def generate(prompt, refs=(), model=MODEL, aspect='9:16', size='1K', sleep=time.sleep):
    """PNG/JPEG bytes. Raises vg.AllKeysSpent when no key can make images."""
    parts = [{'inlineData': {'mimeType': mimetypes.guess_type(r)[0] or 'image/png',
                             'data': base64.b64encode(open(r, 'rb').read()).decode()}} for r in refs]
    parts.append({'text': prompt})
    body = {'contents': [{'parts': parts}],
            'generationConfig': {'responseModalities': ['IMAGE'], 'imageConfig': {'aspectRatio': aspect, 'imageSize': size}}}
    for key in vg.keys():
        if vg.is_spent(key, model): continue
        for attempt in range(3):
            status, d = vg.post(model, body, key)
            if status == 429 and not vg.is_daily_limit(status, d) and 'limit: 0' not in json.dumps(d) and attempt < 2:
                sleep(65); continue
            break
        if status == 429 and 'limit: 0' in json.dumps(d):
            print(f'  key {vg.fingerprint(key)}: no image quota (billing off); next key', file=sys.stderr); continue
        if vg.is_daily_limit(status, d):
            vg.mark_spent(key, model); continue
        if vg.bad_key(status, d): continue
        if 'error' in d: sys.exit(f'{model} error {status}: {json.dumps(d)[:300]}')
        for p in d.get('candidates', [{}])[0].get('content', {}).get('parts', []):
            if 'inlineData' in p: return base64.b64decode(p['inlineData']['data'])
        print('  no image in the answer:', json.dumps(d)[:300], file=sys.stderr); return None
    raise vg.AllKeysSpent('no key can make images; use the Gemini web route')


if __name__ == '__main__':
    a = argparse.ArgumentParser()
    a.add_argument('out'); a.add_argument('prompt')
    a.add_argument('--ref', action='append', default=[]); a.add_argument('--model', default=MODEL)
    a.add_argument('--aspect', default='9:16'); a.add_argument('--size', default='1K')
    a = a.parse_args()
    img = generate(a.prompt, a.ref, a.model, a.aspect, a.size)
    if img is None: sys.exit('no image made')
    open(a.out, 'wb').write(img); print('wrote', a.out)
