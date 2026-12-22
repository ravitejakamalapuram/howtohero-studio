#!/usr/bin/env python3
"""Refuses an Inbox card that the publisher could never post, before inbox.sh sends it.

A card of a serialized channel (data.channel in platforms/youtube.json "channels", e.g. anaadi) must have a
data.group one of its series uses, be a one-off special with data.youtubeAt, or be posted by hand (data.handPost)
(anaadi SKILL.md). The Inbox enforces the same rule itself (declareCardRules, sent by the publisher), so this is only
an early, clearer message. Otherwise the
publisher only finds out later and raises an "unknown group" to-do (owner, 3 Dec 2026: it happened twice).
Usage: card_check.py '<inbox.sh call json>'  -> exit 0, or exit 2 with the reason on stderr.
"""
import datetime as dt
import json
import os
import re
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')


def channels():
    with open(os.path.join(ROOT, 'platforms', 'youtube.json'), encoding='utf-8') as f:
        return json.load(f).get('channels', {})


def iso(value):
    """True when the publisher can read it as a time (publish.py stamp)."""
    try:
        dt.datetime.fromisoformat(str(value).replace('Z', '+00:00'))
        return True
    except ValueError:
        return False


def unreadable(body):
    """The owner reads an idea's summary as it is, on Telegram: it has to be short and need no file."""
    if body.get('action') != 'add' or body.get('type') != 'idea':
        return ''
    summary = str(body.get('summary') or '')
    if len(summary) <= 900 and not re.search(r'\.(md|json)\b', summary):
        return ''
    return ('An idea summary is what the owner reads on Telegram: plain words, at most 900 characters, no file paths '
            '(they cannot open them). Say what it is, the story in a few lines, when it posts and what Approve does.')


def problem(body, chans):
    """The reason this call would make an unpostable or unreadable card, or '' when it is fine."""
    if unreadable(body):
        return unreadable(body)
    if body.get('action') == 'add':
        data = body.get('data')
    elif body.get('action') in ('update', 'release'):
        data = (body.get('set') or {}).get('data')
    else:
        return ''
    if not isinstance(data, dict) or (body.get('type') or (body.get('set') or {}).get('type') or 'video') != 'video':
        return ''
    channel = str(data.get('channel') or '').strip().lower()
    if channel not in chans:
        return ''
    if data.get('youtubeAt') and not iso(data['youtubeAt']):
        return f'data.youtubeAt "{data["youtubeAt"]}" is not an ISO time (like 2026-12-09T18:00:00+05:30), so it would never post.'
    cfg = chans[channel]
    groups = [cfg.get('group', '')] + list(cfg.get('groups', {}))
    group = str(data.get('group') or cfg.get('group', '')).strip().lower()
    if group in groups:
        sure_video = data.get('group') or (body.get('action') == 'add' and body.get('type') == 'video')
        if sure_video and not str(data.get('episode', '')).strip().isdigit():
            return f'data.episode "{data.get("episode")}" is not a number; a {channel} series episode needs one to post.'
        return ''
    if data.get('youtubeAt') or data.get('handPost') is True:
        return ''
    return (f'data.group "{data.get("group")}" is not a {channel} series ({", ".join(groups)}), so it would never post. '
            'Use one of those, make it a one-off special (add data.youtubeAt, an ISO time), or, for a post the owner '
            'makes by hand, add data.handPost true.')


if __name__ == '__main__':
    why = problem(json.loads(sys.argv[1]), channels())
    if why:
        print(f'card_check: {why}', file=sys.stderr)
        sys.exit(2)
