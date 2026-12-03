#!/usr/bin/env python3
"""Refuses an Inbox card that the publisher could never post, before inbox.sh sends it.

A card of a serialized channel (data.channel in platforms/youtube.json "channels", e.g. anaadi) must have a
data.group one of its series uses, or be a one-off special with data.youtubeAt (anaadi SKILL.md). Otherwise the
publisher only finds out later and raises an "unknown group" to-do (owner, 3 Dec 2026: it happened twice).
Usage: card_check.py '<inbox.sh call json>'  -> exit 0, or exit 2 with the reason on stderr.
"""
import json
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')


def channels():
    with open(os.path.join(ROOT, 'platforms', 'youtube.json'), encoding='utf-8') as f:
        return json.load(f).get('channels', {})


def problem(body, chans):
    """The reason this call would make an unpostable card, or '' when it is fine."""
    if body.get('action') == 'add':
        data = body.get('data')
    elif body.get('action') in ('update', 'release'):
        data = (body.get('set') or {}).get('data')
    else:
        return ''
    if not isinstance(data, dict) or (body.get('type') or (body.get('set') or {}).get('type') or 'video') != 'video':
        return ''
    channel = str(data.get('channel') or '').strip().lower()
    if channel not in chans or data.get('youtubeAt'):
        return ''
    cfg = chans[channel]
    groups = [cfg.get('group', '')] + list(cfg.get('groups', {}))
    group = str(data.get('group') or cfg.get('group', '')).strip().lower()
    if group in groups:
        return ''
    return (f'data.group "{data.get("group")}" is not a {channel} series ({", ".join(groups)}), so it would never post. '
            'Use one of those, or make it a one-off special: keep the group and add data.youtubeAt (ISO time).')


if __name__ == '__main__':
    why = problem(json.loads(sys.argv[1]), channels())
    if why:
        print(f'card_check: {why}', file=sys.stderr)
        sys.exit(2)
