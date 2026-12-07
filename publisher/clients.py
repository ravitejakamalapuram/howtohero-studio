"""The two clients learn.py uses: the Inbox and Social Media Publisher (Apps Script web apps, token in the body).
The posting scheduler that used to share this folder now lives in social-media-publisher (scheduler/publisher)."""
import json
import os
import urllib.request

LIST_ALL = 1000  # a list call with this limit means "every match": inbox() pages through them
LIST_PAGE = 500


def call(url, token, body):
    body = dict(body, token=token)
    req = urllib.request.Request(url, data=json.dumps(body).encode(), headers={'Content-Type': 'application/json'})
    with urllib.request.urlopen(req, timeout=120) as r:  # Apps Script answers POST with a redirect to GET
        out = json.loads(r.read().decode())
    if not out.get('ok'):
        raise RuntimeError(f"{body['action']}: {out.get('error')}")
    return out


def inbox(body):
    url, token = os.environ['INBOX_URL'], os.environ['INBOX_TOKEN']
    if body.get('action') != 'list' or body.get('limit') != LIST_ALL:
        return call(url, token, body)
    out = call(url, token, dict(body, limit=LIST_PAGE, offset=0))
    items, seen = list(out.get('items', [])), {i['id'] for i in out.get('items', [])}
    last = 0
    while out.get('next') is not None and out['next'] > last:  # an Inbox without paging never sends next: one page
        last = out['next']
        out = call(url, token, dict(body, limit=LIST_PAGE, offset=last))
        fresh = [i for i in out.get('items', []) if i['id'] not in seen]  # an item that moved between pages shows once
        seen.update(i['id'] for i in fresh)
        items += fresh
        if not out.get('items'):
            break
    return dict(out, items=items, count=len(items), offset=0, next=None)


def social(body):
    return call(os.environ['SOCIAL_URL'], os.environ['SOCIAL_TOKEN'], body)
