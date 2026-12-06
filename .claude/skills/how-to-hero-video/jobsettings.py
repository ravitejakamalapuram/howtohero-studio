#!/usr/bin/env python3
"""The How To Hero job limits, with the owner's values from Inbox Settings.

The numbers the build, fix and scout runs work by live on the Inbox card "How To Hero · Jobs" (Settings, Publishing
rules). flow.json next to this file holds only their defaults: this script declares the card from it every time a job
starts, and an unreachable Inbox falls back to it.

    python3 jobsettings.py   -> flow.json as JSON, with the card's values in place (needs INBOX_URL and INBOX_TOKEN)

The jobs read every number from this output (build.*, fix.*, scout.*), never from flow.json directly.
"""
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
APP = 'How To Hero · Jobs'

# (card key, flow.json path, section, label, type, min, max, unit, help)
JOBS = [
    ('buildPaused', 'build.paused', 'Build run', 'Pause all How To Hero builds', 'bool', None, None, None,
     'On: the build run makes no video, rebuilds and fixes nothing. News and ideas wait as approved cards.'),
    ('maxQueueDays', 'build.maxQueueDays', 'Build run', 'Build no new ideas while the queue is longer than', 'int', 1, 60, 'days',
     'Approved evergreen videos waiting to post, in days at the card\'s post times. Over this, the run builds only news. '
     'Ideas built far ahead wait months and miss newer rules.'),
    ('maxPerRun', 'build.maxPerRun', 'Build run', 'Videos built in one run', 'int', 0, 50, 'videos', None),
    ('budgetMinutes', 'build.budgetMinutes', 'Build run', 'Time a run may take', 'int', 10, 480, 'min',
     'A run starts no new video after this long.'),
    ('maxRebuildsPerRun', 'build.maxRebuildsPerRun', 'Build run', 'Queued videos rebuilt under the hook rules in one run', 'int', 0, 20, 'videos',
     '0 stops the rebuilds.'),
    ('maxVersionsPerRun', 'build.maxVersionsPerRun', 'Build run', 'Platform versions made in one run', 'int', 0, 30, 'videos', None),
    ('maxFixes', 'fix.maxFixes', 'Fixes', 'Fix attempts per rejected item', 'int', 0, 10, 'tries',
     'An item rejected more times than this is left rejected.'),
    ('fixesPerRun', 'fix.maxPerRun', 'Fixes', 'Rejected items fixed in one run', 'int', 0, 10, 'items', None),
    ('newsMin', 'scout.newsMin', 'Scout', 'News cards a day: at least', 'int', 0, 20, 'cards',
     'Fewer qualifying stories: the scout looks back a week for the best ones.'),
    ('newsMax', 'scout.newsMax', 'Scout', 'News cards a day: at most', 'int', 0, 30, 'cards', None),
    ('fastLane', 'scout.fastLane', 'Scout', 'Stories a day added already approved', 'int', 0, 3, 'stories',
     'The best story skips the card approval so it is built the same day. 0 sends every story for approval.'),
    ('maxPendingIdeas', 'scout.maxPendingIdeas', 'Scout', 'Stop adding ideas when this many wait for you', 'int', 0, 200, 'ideas', None),
    ('maxIdeaBacklog', 'scout.maxIdeaBacklog', 'Scout', 'Idea backlog (waiting plus approved) counted as full at', 'int', 0, 500, 'ideas', None),
    ('ideasWhenBacklogged', 'scout.ideasWhenBacklogged', 'Scout', 'Ideas a day while the backlog is full', 'int', 0, 20, 'ideas', None),
    ('mixCuriosity', 'scout.mix.curiosity', 'Scout', 'Idea mix a day: curiosity', 'int', 0, 20, 'ideas',
     'Big questions about people, told as a story (IDEAS.md). A kind with no good card gets fewer, never another kind.'),
    ('mixExplainer', 'scout.mix.explainer', 'Scout', 'Idea mix a day: explainer', 'int', 0, 20, 'ideas', 'How a machine or a natural process works.'),
    ('mixFact', 'scout.mix.fact', 'Scout', 'Idea mix a day: fact', 'int', 0, 20, 'ideas', 'One surprising, checkable fact or myth-buster.'),
    ('docsPerWeek', 'scout.docsPerWeek', 'Scout', 'Documentary ideas a week', 'int', 0, 7, 'ideas', None),
    ('docDay', 'scout.docDay', 'Scout', 'Documentary ideas only on', 'choice', None, None, None, None),
    ('maxOpenDocs', 'scout.maxOpenDocs', 'Scout', 'Documentary ideas open at once: at most', 'int', 0, 20, 'ideas', None),
]


def load_flow():
    with open(os.path.join(HERE, 'flow.json')) as fh:
        return json.load(fh)


DAYS = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']


def get(flow, path):
    for part in path.split('.'):
        flow = flow.get(part) if isinstance(flow, dict) else None
    return flow


def declare(flow=None):
    """The card's settings, defaults from flow.json (what the publisher sends with declareSettings)."""
    flow = flow or load_flow()
    out = []
    for key, path, section, label, type_, lo, hi, unit, help_ in JOBS:
        d = get(flow, path)
        s = {'key': key, 'section': section, 'label': label, 'type': type_}
        if type_ == 'choice':
            s.update(default=d if d in DAYS else 'Sunday', choices=DAYS)
        else:
            s['default'] = bool(d) if type_ == 'bool' else int(d if d is not None else 0)
        if type_ == 'int':
            s.update(min=min(lo, s['default']), max=max(hi, s['default']))
        if unit:
            s['unit'] = unit
        if help_:
            s['help'] = help_
        out.append(s)
    return out


def merged(values, flow=None):
    """flow.json with the card's values (as the Inbox returns them) written over it."""
    flow = flow or load_flow()
    for key, path, *_ in JOBS:
        if key in values and values[key] is not None:
            *parents, last = path.split('.')
            node = flow
            for part in parents:
                node = node.setdefault(part, {})
            node[last] = values[key]
    return flow


def declare_card():
    """Tells the Inbox this card's settings (defaults from flow.json), so the card exists and stays current without the
    publisher. Best effort: a failure here never stops a job; the values are read right after."""
    try:
        body = json.dumps({'action': 'declareSettings', 'app': APP, 'settings': declare()})
        subprocess.run([os.path.join(HERE, 'inbox.sh'), 'call', body], capture_output=True, text=True, timeout=120, check=True)
    except Exception as e:  # never print the reply: it may hold links
        print(f'jobsettings: card not declared ({type(e).__name__})', file=sys.stderr)


def main():
    values, err = None, None
    declare_card()
    for _ in range(2):
        try:
            out = subprocess.run([os.path.join(HERE, 'inbox.sh'), 'call', '{"action":"settings"}'],
                                 capture_output=True, text=True, timeout=600, check=True).stdout
            values = ((json.loads(out).get('apps') or {}).get(APP) or {}).get('values') or {}
            break
        except Exception as e:  # never print the reply: it may hold links
            err = type(e).__name__
    if values is None:
        # Fail closed: the owner may have paused builds or lowered a limit on the card. The defaults are printed for
        # reference, but the exit code tells the job to stop.
        print(f'jobsettings: Inbox not reached twice ({err}); the owner\'s settings are unknown', file=sys.stderr)
        print(json.dumps(merged({}), indent=1))
        sys.exit(2)
    if not values:
        print(f'jobsettings: no "{APP}" card in the Inbox yet; using flow.json', file=sys.stderr)
    print(json.dumps(merged(values), indent=1))


if __name__ == '__main__':
    main()
