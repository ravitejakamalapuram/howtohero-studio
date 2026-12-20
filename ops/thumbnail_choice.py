#!/usr/bin/env python3
"""Which long-form videos need a thumbnail-choice card, and what to do with the answers.

Owner rule (20 Dec 2026): for every long-form video on every channel, the owner picks between the current thumbnail and a
new one on a second Inbox card (type "thumbnail"). The video card goes out unchanged. Shorts and Reels never get one.
Reads Inbox `list` replies (type video and type thumbnail) on stdin, one JSON object after another, and prints the plan:
  make: long videos still to be posted that have no thumbnail card yet, or whose last one was rejected (with the reasons)
  push: videos already uploaded to YouTube (a posted link in data.posted.youtube) whose owner picked the new thumbnail, which the app must send to YouTube itself
Usage: inbox.sh call '{"action":"list","type":"video","limit":1000}' > /tmp/v.json; inbox.sh call '{"action":"list","type":"thumbnail","limit":1000}' > /tmp/t.json; cat /tmp/v.json /tmp/t.json | thumbnail_choice.py
"""
import datetime as dt
import json
import re
import sys

MAX_ROUNDS = 4  # after this many cards for one video, stop and tell the owner instead of making more
OPEN_VIDEO = ('pending', 'approved', 'building', 'ready', 'scheduled')


def data(card):
    d = card.get('data')
    if isinstance(d, str):
        try:
            d = json.loads(d or '{}')
        except ValueError:
            d = {}
    return d if isinstance(d, dict) else {}


def youtube_title(card):
    d = data(card)
    meta = d.get('meta') if isinstance(d.get('meta'), dict) else {}
    yt = meta.get('youtube') if isinstance(meta.get('youtube'), dict) else {}
    return str(yt.get('title') or d.get('yt') or '')


def is_long(card):
    """A documentary (series DOC or format doc), or an Anaadi card whose YouTube title lacks #shorts (Anaadi's own rule for a
    Short). The tag is no signal for How To Hero: most of its Shorts carry none. Anything else is not long."""
    d = data(card)
    if card.get('type') != 'video' or d.get('test'):
        return False
    if str(d.get('series') or '').upper() == 'DOC' or d.get('format') == 'doc':
        return True
    title = youtube_title(card)
    return d.get('channel') == 'anaadi' and bool(title) and '#shorts' not in title.lower()


def not_public_yet(card, now):
    """Uploaded to YouTube ahead, to go public later (data.youtubeAt or publishAt in the future)."""
    for key in ('youtubeAt', 'publishAt'):
        try:
            at = dt.datetime.fromisoformat(str(data(card).get(key)).replace('Z', '+00:00'))
        except ValueError:
            continue
        if at.tzinfo and at > now:
            return True
    return False


def youtube_id(card):
    link = data(card).get('posted', {})
    link = link.get('youtube') if isinstance(link, dict) else ''
    m = re.search(r'(?:v=|youtu\.be/|shorts/)([\w-]{11})', str(link or ''))
    return m.group(1) if m else ''


def plan(items, now=None):
    now = now or dt.datetime.now(dt.timezone.utc)
    videos = {c['id']: c for c in items if c.get('type') == 'video'}
    by_target = {}
    for c in items:
        if c.get('type') == 'thumbnail':
            by_target.setdefault(str(data(c).get('target') or ''), []).append(c)
    make, push, stop = [], [], []
    for vid, v in videos.items():
        if not is_long(v):
            continue
        cards = by_target.get(vid, [])
        # Already uploaded to YouTube (posted, or uploaded ahead for its own publish time): the Inbox swap changed only
        # the card, so the chosen thumbnail must be sent to YouTube.
        for c in cards:
            d = data(c)
            if c.get('status') in ('done', 'approved') and d.get('choice') == 'new' and not d.get('pushed') and youtube_id(v):
                push.append({'card': c['id'], 'target': vid, 'videoId': youtube_id(v), 'thumb': d.get('thumb')})
        if v.get('status') == 'posted' and not not_public_yet(v, now):
            continue  # already public: the owner's pick no longer matters for its first impressions
        if v.get('status') not in OPEN_VIDEO + ('posted',):
            continue
        if any(c.get('status') in ('pending', 'approved', 'done') for c in cards):
            continue  # one is waiting, or the owner has chosen
        if len(cards) >= MAX_ROUNDS:
            stop.append({'target': vid, 'rounds': len(cards)})
            continue
        reasons = [str(c.get('note') or '') for c in cards if c.get('status') == 'rejected' and c.get('note')]
        make.append({'target': vid, 'title': v.get('title'), 'channel': data(v).get('channel') or data(v).get('app'),
                     'newId': f'thumb-{vid}-{len(cards) + 1}', 'round': len(cards) + 1, 'reasons': reasons,
                     'currentThumb': data(v).get('thumb') or ''})
    return {'make': make, 'push': push, 'stop': stop}


def read_items(text):
    dec, i, items = json.JSONDecoder(), 0, []
    while i < len(text):
        while i < len(text) and text[i].isspace():
            i += 1
        if i >= len(text):
            break
        obj, i = dec.raw_decode(text, i)
        items += obj.get('items', []) if isinstance(obj, dict) else obj
    return items


if __name__ == '__main__':
    print(json.dumps(plan(read_items(sys.stdin.read())), indent=2, ensure_ascii=False))
