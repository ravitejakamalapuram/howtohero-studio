#!/usr/bin/env python3
"""Record Anaadi's Telugu lines with an expressive storyteller voice (Gemini speech).

Usage:
  voice_gemini.py queue EPISODE_DIR POST_DATE [MODEL] [VOICE] [TEMPO]   add an episode, then record the queue
  voice_gemini.py run                                                   record the queue
  voice_gemini.py status                                                show the queue
  voice_gemini.py EPISODE_DIR [MODEL] [VOICE] [TEMPO]                   one episode, outside the queue

The queue (/mnt/project-files/anaadi/voice-queue.json, shared by every thread) is recorded in post-date
order, earliest first, so episodes don't fight over the free daily takes. Whichever thread runs it records
every queued episode, not only its own; a thread just checks its wav/ folder afterwards. One run at a time
(a lock next to the queue).

Reads script.json ([{id, te, mood}]) and writes wav/<id>.wav. "mood" is a note for the writer only: the
voice gets the Telugu text alone, so put the feeling into the words and the punctuation. A line that already
has a wav is skipped, so a run that stops at the daily limit is continued later.

Keys: the first key is the one the cloud proxy adds by itself (GEMINI_API_KEY). More keys, from the owner's
other Google accounts, go comma-separated in GEMINI_API_KEYS; they are sent as ?key=, which the proxy leaves
alone. When a key reaches its daily limit the next one is used; spent keys are noted (by fingerprint, never
the key) next to the queue until the next Pacific midnight, when Google resets the free quota.
Every episode keeps ONE model and voice for all its lines; changing key does not change the voice.
"""
import base64, datetime, hashlib, json, os, subprocess, sys, time, urllib.error, urllib.request, uuid

API = 'https://generativelanguage.googleapis.com/v1beta/models/'
QUEUE = os.environ.get('ANAADI_VOICE_QUEUE', '/mnt/project-files/anaadi/voice-queue.json')
MODEL, VOICE = 'gemini-3.8-flash-tts', 'Charon'
TEMPO = 0.9   # for gemini-3.8-flash-tts, whose plain reading is brisk (about 0.07 s a character); set 1.06 for
              # gemini-3.1-flash-tts-preview, which reads slower. Aim for about 0.08 s a character.
PROXY = 'proxy'


class AllKeysSpent(Exception):
    pass


class BadLine(Exception):
    pass


def write_json(path, data):
    # Readers on other containers must never see a half-written file: write aside, then swap in.
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = f'{path}.{uuid.uuid4().hex}.tmp'
    with open(tmp, 'w') as f: json.dump(data, f, indent=1, ensure_ascii=False)
    os.replace(tmp, path)


def keys():
    extra = [k.strip() for k in os.environ.get('GEMINI_API_KEYS', '').split(',') if k.strip()]
    return [PROXY] + [k for k in dict.fromkeys(extra) if k != os.environ.get('GEMINI_API_KEY')]


def fingerprint(key):
    return PROXY if key == PROXY else hashlib.sha256(key.encode()).hexdigest()[:10]


def pacific_day(now=None):
    # Free quotas reset at midnight Pacific. UTC-8 is used all year: during daylight time a key is
    # retried an hour late, which costs nothing.
    return ((now or datetime.datetime.now(datetime.timezone.utc)) - datetime.timedelta(hours=8)).strftime('%Y-%m-%d')


def _spent_path():
    return os.path.join(os.path.dirname(QUEUE), 'voice-keys-spent.json')


def spent_today():
    try: d = json.load(open(_spent_path()))
    except (OSError, ValueError): return set()
    return set(d.get(pacific_day(), []))


def slot(key, model):
    # Free daily limits are per key AND per model, so a key spent on one model still has the other's takes.
    return f'{fingerprint(key)}/{model}'


def is_spent(key, model):
    s = spent_today()
    return slot(key, model) in s or model == MODEL and fingerprint(key) in s   # bare entries: before 3 Dec 2026


def mark_spent(key, model):
    write_json(_spent_path(), {pacific_day(): sorted(spent_today() | {slot(key, model)})})


def post(model, body, key):
    """One request. Returns (http status, parsed json)."""
    url = f'{API}{model}:generateContent'
    hdr = {'Content-Type': 'application/json'}
    if key == PROXY: hdr['x-goog-api-key'] = os.environ.get('GEMINI_API_KEY', 'from-proxy')
    else: url += '?key=' + key
    req = urllib.request.Request(url, json.dumps(body).encode(), hdr)
    try:
        with urllib.request.urlopen(req, timeout=180) as r: return r.status, json.load(r)
    except urllib.error.HTTPError as e:
        try: return e.code, json.load(e)
        except ValueError: return e.code, {'error': {'code': e.code}}


def is_daily_limit(status, d):
    return status == 429 and 'PerDay' in json.dumps(d)


def bad_key(status, d):
    return status in (401, 403) or status == 400 and 'API_KEY_INVALID' in json.dumps(d)


def speak(text, model, voice, sleep=time.sleep):
    """Audio part of the answer, rotating keys on daily limits. Raises AllKeysSpent."""
    body = {"contents": [{"parts": [{"text": text}]}],
            "generationConfig": {"responseModalities": ["AUDIO"],
                                 "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voice}}}}}
    refused = 0
    for key in keys():
        if is_spent(key, model): continue
        for attempt in range(3):
            touch_lock()
            status, d = post(model, body, key)
            if status == 429 and not is_daily_limit(status, d) and attempt < 2:
                sleep(65); continue                # per-minute limit: wait it out on the same key
            break
        if is_daily_limit(status, d):
            print(f'  key {fingerprint(key)} spent for today on {model}; next key', file=sys.stderr)
            mark_spent(key, model); continue
        if bad_key(status, d):                     # not remembered: the next run tries it again
            print(f'  key {fingerprint(key)} refused ({status}): {json.dumps(d)[:200]}; next key', file=sys.stderr)
            refused += 1; continue
        if 'error' in d: sys.exit(f'{model} error {status}: {json.dumps(d)[:300]}')
        try: return d['candidates'][0]['content']['parts'][0]['inlineData']
        except (KeyError, IndexError):
            print('  no audio in the answer:', json.dumps(d)[:300], file=sys.stderr); return None
    if refused: sys.exit(f'{refused} key(s) were refused (not a daily limit); check the keys and the model name')
    raise AllKeysSpent(f'all {len(keys())} keys are spent for today; the queue continues after midnight Pacific (1:30 PM IST)')


def take(l, out, model, voice):
    # Only the Telugu text is sent. Since 2026-11-22 these models read any instruction in the prompt aloud
    # ("Say warmly: ..." included) and refuse a system instruction, so the mood note is no longer sent.
    p = speak(l['te'], model, voice)
    if not p: return None
    open(out + '.bin', 'wb').write(base64.b64decode(p['data']))
    pre = [] if 'wav' in p.get('mimeType', '') else ['-f', 's16le', '-ar', '24000', '-ac', '1']
    subprocess.run(['ffmpeg', '-v', 'error', '-y'] + pre + ['-i', out + '.bin', '-af',
                    'silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse,atempo=%s,loudnorm=I=-18:TP=-2' % TEMPO,
                    '-ar', '48000', '-ac', '1', out], check=True)
    os.remove(out + '.bin')
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', out],
                                capture_output=True, text=True).stdout)


def record(ep, model=MODEL, voice=VOICE, tempo=None):
    """Record every missing line of one episode. Raises AllKeysSpent."""
    global TEMPO
    TEMPO = float(tempo) if tempo else 0.9
    os.makedirs(ep + '/wav', exist_ok=True)
    for l in json.load(open(ep + '/script.json')):
        out = f"{ep}/wav/{l['id']}.wav"
        if os.path.exists(out): continue
        limit = 3 + len(l['te']) * 0.17
        for n in range(2):                       # one retake at most: takes are scarce
            d = take(l, out, model, voice); time.sleep(8)
            if d and d <= limit: break
            print(f"  line {l['id']} take {n + 1} rejected: {d and round(d, 1)} s, limit {round(limit, 1)} s", file=sys.stderr)
            if os.path.exists(out): os.remove(out)
        else: raise BadLine(f"{ep} line {l['id']}: two bad takes (too long or no audio); shorten the line")
        print(ep, l['id'], round(d, 2), 's')


# ---- shared queue ----

def load_queue():
    try: return json.load(open(QUEUE))
    except FileNotFoundError: return []     # a broken file stops here instead of being overwritten


def missing(ep):
    try: lines = json.load(open(ep + '/script.json'))
    except (OSError, ValueError): return -1
    return sum(not os.path.exists(f"{ep}/wav/{l['id']}.wav") for l in lines)


def add(ep, post_date, model=MODEL, voice=VOICE, tempo=None):
    datetime.date.fromisoformat(post_date)    # YYYY-MM-DD, or it stops here
    ep = os.path.abspath(ep).rstrip('/')
    entry = {'ep': ep, 'postDate': post_date, 'model': model, 'voice': voice, 'tempo': tempo}
    for _ in range(5):       # threads may add at the same moment: write, wait, and check our entry survived
        q = [e for e in load_queue() if e['ep'] != ep] + [entry]
        write_json(QUEUE, sorted(q, key=lambda e: (e['postDate'], e['ep'])))
        time.sleep(1)
        if entry in load_queue(): return
    sys.exit('could not add the episode to the voice queue; run the command again')


def order():
    """Queued episodes that still miss lines, earliest post date first."""
    return [e for e in sorted(load_queue(), key=lambda e: (e['postDate'], e['ep'])) if missing(e['ep']) > 0]


def _lock():
    return QUEUE + '.lock'


TOKEN = uuid.uuid4().hex


def _ours():
    try: return open(_lock() + '/owner').read() == TOKEN
    except OSError: return False


def touch_lock():
    if _ours(): os.utime(_lock())


def take_lock(stale=1800):
    # The lock is a folder holding this run's token; it is touched before every request.
    if os.path.isdir(_lock()) and time.time() - os.path.getmtime(_lock()) > stale:
        try: os.rename(_lock(), f'{_lock()}.dead.{TOKEN}')   # a run that died; only one taker wins the rename
        except OSError: return False
    try: os.mkdir(_lock())
    except FileExistsError: return False
    open(_lock() + '/owner', 'w').write(TOKEN)
    return True


def release_lock():
    if _ours():
        os.remove(_lock() + '/owner'); os.rmdir(_lock())


def run():
    if not take_lock():
        sys.exit('another thread is recording the queue now and will record your episode too; check your wav/ folder later')
    failed, used_up, spent = set(), set(), None
    try:
        while True:          # read the queue again after each episode, so episodes added meanwhile are recorded
            todo = [e for e in order() if e['ep'] not in failed and e['model'] not in used_up]
            if not todo: break
            e = todo[0]
            print(f"{e['postDate']} {e['ep']}: {missing(e['ep'])} lines to record")
            try: record(e['ep'], e['model'], e['voice'], e.get('tempo'))
            except BadLine as x: print(x, file=sys.stderr); failed.add(e['ep'])
            except AllKeysSpent as x: spent = x; used_up.add(e['model']); continue   # later episodes may use another model
            if missing(e['ep']) > 0: failed.add(e['ep'])     # never loop on an episode that did not finish
    finally:
        release_lock()
    if spent and any(missing(e['ep']) > 0 for e in load_queue()):
        status(); sys.exit(str(spent))
    status()
    if failed: sys.exit('stopped on a bad line in: ' + ', '.join(sorted(failed)))


def status():
    for e in sorted(load_queue(), key=lambda e: (e['postDate'], e['ep'])):
        n = missing(e['ep'])
        print(e['postDate'], 'done' if n == 0 else 'no script.json' if n < 0 else f'{n} lines left', e['ep'])
    for m in sorted({MODEL} | {e['model'] for e in load_queue()}):
        print(f'{m}: {sum(not is_spent(k, m) for k in keys())} of {len(keys())} keys left today')


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['queue']: add(*a[1:7]); run()
    elif a[:1] == ['run']: run()
    elif a[:1] == ['status']: status()
    else:
        try: record(*a[:4])
        except (AllKeysSpent, BadLine) as x: sys.exit(str(x))
