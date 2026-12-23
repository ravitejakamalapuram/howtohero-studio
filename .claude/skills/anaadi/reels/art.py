#!/usr/bin/env python3
"""Code-drawn clips for two Numbers reels (vasuki-mandara, puranic-iq), then build.json for tools/build_episode.py.
Usage: art.py EPISODE_DIR   (needs script.json and wav/ there; then run tools/build_episode.py EPISODE_DIR)"""
import json, os, shutil, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE + '/../tools')
from build_episode import timeline, XF
ep = os.path.abspath(sys.argv[1]); name = os.path.basename(ep)
ART = '/mnt/project-files/anaadi'
lines = json.load(open(ep + '/script.json'))
if name == 'puranic-iq':   # hold each level on screen: pad its short spoken line with silence
    os.makedirs(ep + '/wav-raw', exist_ok=True)
    for i, secs in {1: 7.3, 2: 7.3, 3: 7.3, 4: 7.3, 5: 3.0}.items():
        raw = f'{ep}/wav-raw/{i}.wav'
        if not os.path.exists(raw): shutil.copy(f'{ep}/wav/{i}.wav', raw)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', raw, '-af', 'apad', '-t', str(secs), f'{ep}/wav/{i}.wav'], check=True)
_, starts, total = timeline(ep, lines)
cut = [0.0] + [starts[l['id']][0] - 0.15 for l in lines[1:]] + [total]
durs = [cut[i + 1] - cut[i] + XF + 0.3 for i in range(len(lines))]
assets = ({k: f'{ART}/ep22/frame-{k}.png' for k in 'BCE'} if name == 'vasuki-mandara'
          else {'B': f'{ART}/scenery/06-wheel-of-time.png'})
os.makedirs(ep + '/clips', exist_ok=True)
json.dump({'name': name, 'durs': durs, 'assets': assets, 'fonts': HERE + '/../tools/fonts', 'out': ep + '/clips'}, open(ep + '/art.json', 'w'))
subprocess.run(['node', HERE + '/art.cjs', ep + '/art.json'] + sys.argv[2:], check=True)

n = len(lines)
if name == 'vasuki-mandara':
    sfx = ['deep ocean waves', 'a soft whoosh transition', 'a deep cinematic impact boom', 'a whoosh sweep', 'three quick rising notes', 'a heavy deep whoosh', 'deep ocean waves', 'one clear ringing note']
    cfg = {'episode': {'label': 'ఎవరు ఎంత పెద్ద?', 'title': 'మందరం & వాసుకి', 'followFor': 'మరిన్ని లెక్కల కథల', 'top': 130},
           'tags': [{'text': 'ఆధారం: మహాభారతం, ఆది పర్వం (ఆస్తీక పర్వం)', 'segment': 2}]}
else:
    sfx = ['one clear ringing note'] + ['a small dry wooden tick'] * 4 + ['three quick rising notes']
    cfg = {'episode': {'label': 'Puranic IQ Test', 'title': '16 ప్రశ్నలు', 'followFor': 'మరిన్ని పురాణ కథల', 'noCard': True},
           'tags': [{'text': t, 'segment': i + 1} for i, t in enumerate([
               'ఆధారం: వాల్మీకి రామాయణం, భాగవతం 8.7, 10.1, మహాభారతం', 'ఆధారం: భాగవత పురాణం 7, 8; 3.13',
               'ఆధారం: భాగవత పురాణం 3.15, 4.8, 8.9, 8.19', 'ఆధారం: భాగవతం 4.18, 5.24, 6.18; విష్ణు పురాణం 1.9'])]}
cfg.update(kind='numbers', out=f'anaadi-{name}.mp4', tagTop=1185 if name == 'vasuki-mandara' else 120,
           segments=[{'clip': f'clips/{i}.mp4', 'lines': [i], 'sfx': sfx[i]} for i in range(n)])
json.dump(cfg, open(ep + '/build.json', 'w'), ensure_ascii=False, indent=1)
