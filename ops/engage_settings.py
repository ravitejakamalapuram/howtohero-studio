#!/usr/bin/env python3
"""The engagement caps (heart comments, follow back), with the owner's values from Inbox Settings.

The numbers the engage run (ops/jobs/engage.md) works by live on the Inbox card "Engagement". This file holds their
defaults and declares the card; the run reads the values from here and never from its own text.

    python3 ops/engage_settings.py            -> the caps as JSON (needs INBOX_URL and INBOX_TOKEN)
    python3 ops/engage_settings.py left LOG   -> what is left today, given the day's counts as JSON in LOG

It fails closed: when the Inbox cannot be reached, it exits 2 and the run does nothing. A fresh card starts switched off.
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
INBOX = os.path.join(HERE, '..', '.claude', 'skills', 'how-to-hero-video', 'inbox.sh')
APP = 'Engagement'

# (key, section, label, type, default, min, max, unit, help)
SETTINGS = [
    ('enabled', 'Master switch', 'Engagement on', 'bool', False, None, None, None,
     'Off (the default): the run does nothing. Turn it on only when you want hearts and follow-backs to start.'),
    ('heartsPerDay', 'Daily caps', 'Comments hearted a day (per account)', 'int', 30, 0, 100, 'comments',
     'Real comments on our own posts only.'),
    ('followBackPerDay', 'Daily caps', 'Followers followed back a day (per account)', 'int', 10, 0, 30, 'accounts',
     'Real-looking followers only. Bots, empty profiles and spam are skipped.'),
    ('followCommentersPerDay', 'Daily caps', 'Commenters followed a day (per account)', 'int', 3, 0, 15, 'accounts',
     'Only people with a real, relevant comment.'),
    ('followLikersPerDay', 'Daily caps', 'Likers followed a day (per account)', 'int', 0, 0, 10, 'accounts',
     '0 = never. Likers rarely return, so this stays off unless you choose otherwise.'),
    ('minGapSeconds', 'Pacing', 'Shortest wait between actions', 'int', 25, 10, 600, 'seconds', 'A random wait between the two limits.'),
    ('maxGapSeconds', 'Pacing', 'Longest wait between actions', 'int', 90, 20, 1200, 'seconds', None),
    ('stopOnWarning', 'Safety', 'Stop for the day at the first block warning', 'bool', True, None, None, None,
     'On: any "Try again later", "Action blocked" or login check ends the run and adds a to-do for you.'),
]
CAPS = ['heartsPerDay', 'followBackPerDay', 'followCommentersPerDay', 'followLikersPerDay']


def declare():
    out = []
    for key, section, label, type_, default, lo, hi, unit, help_ in SETTINGS:
        s = {'key': key, 'section': section, 'label': label, 'type': type_, 'default': default}
        if type_ == 'int':
            s.update(min=lo, max=hi)
        if unit:
            s['unit'] = unit
        if help_:
            s['help'] = help_
        out.append(s)
    return out


def defaults():
    return {s[0]: s[4] for s in SETTINGS}


def merged(values):
    """The defaults with the card's values written over them; a bad or unknown value falls back."""
    out = defaults()
    for key in out:
        if values.get(key) is not None and type(values[key]) is type(out[key]):
            out[key] = values[key]
    if out['maxGapSeconds'] < out['minGapSeconds']:
        out['maxGapSeconds'] = out['minGapSeconds']
    return out


def left(caps, done):
    """What may still be done today: each cap minus the day's count, and nothing at all while switched off."""
    if not caps['enabled']:
        return {k: 0 for k in CAPS}
    return {k: max(0, caps[k] - int(done.get(k, 0))) for k in CAPS}


def call(body):
    out = subprocess.run([INBOX, 'call', json.dumps(body)], capture_output=True, text=True, timeout=600, check=True).stdout
    return json.loads(out)


def main(argv):
    try:  # declare is best effort; reading the values is not
        call({'action': 'declareSettings', 'app': APP, 'settings': declare()})
    except Exception as e:  # never print the reply: it may hold links
        print(f'engage_settings: card not declared ({type(e).__name__})', file=sys.stderr)
    values = None
    for _ in range(2):
        try:
            values = ((call({'action': 'settings'}).get('apps') or {}).get(APP) or {}).get('values') or {}
            break
        except Exception as e:
            err = type(e).__name__
    if values is None:
        print(f'engage_settings: Inbox not reached twice ({err}); doing nothing', file=sys.stderr)
        sys.exit(2)
    caps = merged(values)
    if argv[:1] == ['left']:
        done = json.loads(argv[1]) if len(argv) > 1 else {}
        print(json.dumps({**caps, 'left': left(caps, done)}, indent=1))
    else:
        print(json.dumps(caps, indent=1))


if __name__ == '__main__':
    main(sys.argv[1:])
