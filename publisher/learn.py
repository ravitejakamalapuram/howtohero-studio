#!/usr/bin/env python3
"""Weekly report and tuning proposal for one channel (its flow.json), sent as one Inbox card.

1. Applies last week's proposal if the user approved it (writes flow.json; the learn workflow commits it).
2. Scores every posted video at the same age: its day-7 views per platform (data.metrics, stored daily by stats.py)
   divided by that platform's median over the last 28 days, as a log, averaged over its platforms.
3. For each lever (style, hookPattern, kind, length under/over 45 s) it averages the scores per value and shrinks
   them toward 0 by n/(n+8). A value needs MIN_N videos (15 for length) before it counts, and a shrunk difference
   under 20% is ignored as noise.
   It also reports how viewers behaved, per shape of the video's parts (HOOKS.md): the share who left in the first
   3 seconds on Instagram and the share of engaged views on YouTube by hookPattern and opening, and Instagram shares
   per 1,000 views by endCard (data.metrics.<platform>.watch, stored by stats.py). Plain averages, MIN_N videos a value.
4. Proposes style weights only (the one lever flow.json holds), at most 10% up or down a week; the floor in
   flow.json keeps every style in play. Hook, kind and length results are reported for the scout and build to use.
Nothing changes without the user's tap. Run with --dry-run to print the card only.
Needs INBOX_URL and INBOX_TOKEN (SOCIAL_URL and SOCIAL_TOKEN are read by the shared helpers).
"""
import datetime as dt
import json
import math
import os
import re
import statistics
import sys

from publish import inbox, social

FLOW = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '.claude', 'skills', 'how-to-hero-video', 'flow.json')
MIN_N = 8        # videos a value needs before it counts (length needs 15)
NOISE = 0.2      # shrunk differences smaller than 20% are ignored
MAX_STEP = 0.1   # a weight moves at most 10% a week
DRY = '--dry-run' in sys.argv


def apply_approved(flow):
    """Writes the weights of approved proposals into flow.json, then closes them. Returns True if flow.json changed."""
    changed = False
    for item in inbox({'action': 'list', 'type': 'flow-tune', 'status': 'approved', 'limit': 50})['items']:
        weights = (item.get('data') or {}).get('weights') or {}
        for slug, w in weights.items():
            if slug in flow['style']['kits']:
                flow['style']['kits'][slug]['weight'] = w
                changed = True
        if not DRY:
            inbox({'action': 'update', 'id': item['id'], 'ifVersion': item['version'], 'set': {'status': 'done', 'note': 'applied to flow.json'}})
    return changed


def scored(flow):
    """[(video data, score)] for the channel's posted videos that have day-7 views."""
    items = [i for i in inbox({'action': 'list', 'type': 'video', 'status': 'posted', 'limit': 1000})['items']
             if (i.get('data') or {}).get('channel', 'how-to-hero') == flow['channel']]
    now = dt.datetime.now(dt.timezone.utc)
    recent = lambda d: d.get('postedAt') and now - dt.datetime.fromisoformat(d['postedAt'].replace('Z', '+00:00')) < dt.timedelta(days=35)
    base = {}  # platform -> median day-7 views of the videos posted in the last 28 (+7) days
    for i in items:
        d = i.get('data') or {}
        for p, m in (d.get('metrics') or {}).items():
            if recent(d) and m.get('d7') is not None and p != 'carousel':  # the carousel pilot is reported on its own
                base.setdefault(p, []).append(m['d7'])
    base = {p: max(1, statistics.median(v)) for p, v in base.items()}
    out = []
    for i in items:
        d = i.get('data') or {}
        s = [math.log((m['d7'] + 1) / base[p]) for p, m in (d.get('metrics') or {}).items() if m.get('d7') is not None and p in base and p != 'carousel']
        if s:
            out.append((d, sum(s) / len(s), i))
    return out, base


def length_bucket(d):
    m = re.search(r'\|\s*([\d.]+) s\s*\|', d.get('videoRef') or '')
    return None if not m else ('under 45 s' if float(m.group(1)) < 45 else '45 s or more')


LEVERS = {'style': lambda d: d.get('style') or 'classic', 'hookPattern': lambda d: d.get('hookPattern'),
          'opening': lambda d: d.get('opening'), 'endCard': lambda d: d.get('endCard'),
          'kind': lambda d: d.get('kind'), 'length': length_bucket}


def watch(d, platform):
    return ((d.get('metrics') or {}).get(platform) or {}).get('watch') or {}


def skipped(d):
    """Instagram: the share of first views that left in the first 3 seconds, as Instagram reports it."""
    return watch(d, 'instagram').get('skipRate')


def stayed(d):
    """YouTube: percent of views that were engaged (kept playing instead of being swiped away)."""
    w = watch(d, 'youtube')
    return None if w.get('engagedViews') is None or not w.get('views') else min(100, 100 * w['engagedViews'] / w['views'])


def shared(d, platform='instagram'):
    """Instagram: shares per 1,000 views."""
    w = watch(d, platform)
    return None if w.get('shares') is None or not w.get('views') else 1000 * w['shares'] / w['views']


def saved(d, platform='instagram'):
    """Instagram: saves per 1,000 views."""
    w = watch(d, platform)
    return None if w.get('saves') is None or not w.get('views') else 1000 * w['saves'] / w['views']


def carousel_line(datas):
    """The carousel pilot (29 Nov 2026): saves and shares per 1,000 views of the carousels against the same videos'
    Reels, so the content is the same and only the format differs. None before the first carousel has numbers."""
    pairs = [d for d in datas if saved(d, 'carousel') is not None and saved(d) is not None]
    if not pairs:
        return None
    def avg(f, p):
        xs = [x for x in (f(d, p) for d in pairs) if x is not None]
        return f'{statistics.mean(xs):.1f}' if xs else 'n/a'
    return (f"Carousel pilot ({len(pairs)} with numbers): saves per 1,000 views {avg(saved, 'carousel')} vs {avg(saved, 'instagram')} "
            f"for the same videos' Reels; shares {avg(shared, 'carousel')} vs {avg(shared, 'instagram')}. "
            f"Keep carousels after 27 Dec only if saves are clearly higher (about 8 pairs needed).")


def experiment_line(datas, exp):
    """The format experiment (owner pick 3 Dec 2026, flow.json "experiment"): each arm (data.experiment E1/E2/E3)
    against the control, the other How To Hero videos that were not news and posted from start to until.
    Medians of Instagram's 3-second skip rate and average watch time, and shares plus saves per 1,000 views summed
    over the group. An arm wins when its skip rate is at least 8 points lower or its watch time at least 4 s longer,
    and its shares plus saves are not lower. None when flow.json has no experiment."""
    if not exp:
        return None
    start = exp.get('start', '')
    groups = {}
    for d in datas:
        arm = d.get('experiment')
        posted = d.get('postedAt') or ''
        if not arm and (posted < start or posted[:10] > exp.get('until', '9999') or d.get('kind') == 'news' or d.get('series') == 'NEWS'):
            continue
        w = watch(d, 'instagram')
        if w.get('views'):
            groups.setdefault(arm or 'control', []).append(w)
    if not groups:
        return f"Experiment {exp.get('id')}: no videos with day-7 Instagram numbers yet."
    def stats(ws):
        skip = [w['skipRate'] for w in ws if w.get('skipRate') is not None]
        avg = [w['avgWatchTime'] / 1000 for w in ws if w.get('avgWatchTime') is not None]
        views = sum(w['views'] for w in ws)
        acts = sum((w.get('shares') or 0) + (w.get('saves') or 0) for w in ws)
        return (statistics.median(skip) if skip else None, statistics.median(avg) if avg else None, 1000 * acts / views)
    ctl = stats(groups['control']) if groups.get('control') else None
    parts = []
    for arm in ['control'] + sorted(k for k in groups if k != 'control'):
        if arm not in groups:
            continue
        sk, av, sh = stats(groups[arm])
        txt = (f"{arm} ({len(groups[arm])}): skip {'n/a' if sk is None else f'{sk:.0f}%'}, "
               f"watch {'n/a' if av is None else f'{av:.1f} s'}, shares+saves {sh:.1f}/1k")
        if arm != 'control' and ctl and None not in (sk, av, ctl[0], ctl[1]):
            win = (ctl[0] - sk >= 8 or av - ctl[1] >= 4) and sh >= ctl[2]
            txt += ' WINS' if win else ''
        parts.append(txt)
    need = exp.get('quota', 7)
    return (f"Experiment {exp.get('id')} (need {need} per arm): " + '; '.join(parts) +
            '. An arm wins at 8 points lower skip or 4 s longer watch, with shares+saves not lower.')


# (report label, what is measured, the parts it is reported for, True when higher is better, number format)
WATCHED = [('Left in the first 3 s on Instagram (skip rate)', skipped, ('hookPattern', 'opening'), False, '{:.3g}'),
           ('Stayed to watch on YouTube', stayed, ('hookPattern', 'opening'), True, '{:.0f}%'),
           ('Instagram shares per 1,000 views', shared, ('endCard',), True, '{:.1f}'),
           ('Instagram saves per 1,000 views', saved, ('endCard',), True, '{:.1f}')]


def watch_lines(datas):
    """Report lines on how viewers behaved per part shape, best first. A value needs MIN_N videos with that number."""
    lines = []
    for label, measure, parts, higher, fmt in WATCHED:
        for part in parts:
            groups = {}
            for d in datas:
                v, x = LEVERS[part](d), measure(d)
                if v and x is not None:
                    groups.setdefault(v, []).append(x)
            ranked = sorted(((sum(x) / len(x), v, len(x)) for v, x in groups.items() if len(x) >= MIN_N), reverse=higher)
            if ranked:
                lines.append(f'{label}, by {part}: ' + ', '.join(f'{v} {fmt.format(m)} ({n})' for m, v, n in ranked))
    return lines or [f'How viewers stayed, by hook, opening and end card: not enough data yet ({MIN_N} videos per shape).']


def lever_table(rows):
    """{lever: {value: (n, shrunk mean score)}}"""
    t = {}
    for lever, get in LEVERS.items():
        groups = {}
        for d, sc, _ in rows:
            v = get(d)
            if v:
                groups.setdefault(v, []).append(sc)
        need = 15 if lever == 'length' else MIN_N
        t[lever] = {v: (len(x), (sum(x) / len(x)) * len(x) / (len(x) + 8)) for v, x in groups.items() if len(x) >= need}
    return t


def proposal(flow, t):
    new = {}
    for slug, (n, sc) in t['style'].items():
        if slug in flow['style']['kits'] and abs(math.exp(sc) - 1) >= NOISE:
            w = flow['style']['kits'][slug]['weight']
            new[slug] = round(w * min(1 + MAX_STEP, max(1 - MAX_STEP, math.exp(sc))), 2)
    return new


def monetisation():
    """One line on the YouTube Partner Programme thresholds for Shorts: 500 subscribers and 3M Shorts views in 90 days
    for the lower tier (fan funding), 1,000 and 10M for ad revenue. Channel views are lifetime, so they match the
    90-day window only while the channel is under 90 days old."""
    try:
        y = social({'action': 'stats', 'platform': 'youtube', 'limit': 1})
    except Exception as e:  # the rest of the report still goes out
        return f'YouTube monetisation: numbers not available ({e}).'
    subs, views = y.get('followers'), y.get('channelViews')
    if subs is None or views is None:
        return 'YouTube monetisation: subscriber or view count hidden.'
    return (f'YouTube monetisation: {subs:,} subscribers (500 for the lower tier, 1,000 for ads), '
            f'{views:,} channel views (3M Shorts views in 90 days for the lower tier, 10M for ads).')


def instagram():
    """One line on Instagram followers against the growth plan's goal of 500 (the 12-week plan that starts 30 Nov 2026)."""
    try:
        n = social({'action': 'stats', 'platform': 'instagram', 'limit': 1}).get('followers')
    except Exception as e:  # the rest of the report still goes out
        return f'Instagram: numbers not available ({e}).'
    return 'Instagram: follower count hidden.' if n is None else f'Instagram: {n:,} followers (plan goal 500).'


def main():
    flow = json.load(open(FLOW))
    if apply_approved(flow) and not DRY:
        open(FLOW, 'w').write(json.dumps(flow, indent=2, ensure_ascii=False) + '\n')
        print('applied approved weights to flow.json')
    rows, base = scored(flow)
    week = dt.date.today().isocalendar()
    t = lever_table(rows)
    pct = lambda sc: f"{(math.exp(sc) - 1) * 100:+.0f}%"
    lines = [f"{flow['channel']}, week {week[1]}: {len(rows)} posted videos with day-7 views.",
             'Typical day-7 views: ' + (', '.join(f'{p} {v:.0f}' for p, v in sorted(base.items())) or 'none yet') + '.']
    for lever, vals in t.items():
        if vals:
            ranked = sorted(vals.items(), key=lambda kv: -kv[1][1])
            lines.append(f'{lever}: ' + ', '.join(f'{v} {pct(sc)} ({n})' for v, (n, sc) in ranked))
        else:
            lines.append(f"{lever}: not enough data yet ({15 if lever == 'length' else MIN_N} videos per value)")
    lines += watch_lines([d for d, _, _ in rows])
    pilot = carousel_line([d for d, _, _ in rows])
    if pilot:
        lines.append(pilot)
    exp_line = experiment_line([d for d, _, _ in rows], flow.get('experiment'))
    if exp_line:
        lines.append(exp_line)
    lines.append(monetisation())
    lines.append(instagram())
    new = {s: w for s, w in proposal(flow, t).items() if w != flow['style']['kits'][s]['weight']}
    if new:
        lines.append('Proposed style weights: ' + ', '.join(f"{s} {flow['style']['kits'][s]['weight']} -> {w}" for s, w in new.items()) +
                     '. Approve to apply them; reject to keep the weights.')
    else:
        lines.append('No weight change proposed this week. Approve or reject just closes this card.')
    summary = '\n'.join(lines)
    print(summary)
    if not DRY and rows:
        inbox({'action': 'add', 'id': f"learn-{flow['channel']}-{week[0]}-w{week[1]:02d}", 'type': 'flow-tune', 'status': 'pending',
               'title': f"Weekly report: what worked on {flow['channel']}", 'summary': summary,
               'data': {'app': 'How To Hero', 'icon': '📈', 'weights': new, 'channel': flow['channel']}})
    return 0


if __name__ == '__main__':
    sys.exit(main())
