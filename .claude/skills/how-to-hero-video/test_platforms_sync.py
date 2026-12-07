"""platforms/*.json here must equal the owner's copy in social-media-publisher (scheduler/platforms). The scheduler posts
with those limits and times, so it owns them: change them there first, then copy the file here (card_check.py and the
build read this copy). A difference, a missing or extra file fails it. Only an unreachable network skips it, and not on CI."""
import json
import os
import unittest
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
LOCAL = os.path.join(HERE, '..', '..', '..', 'platforms')
OWNER = 'https://raw.githubusercontent.com/ravitejakamalapuram/social-media-publisher/main/scheduler/platforms/'
OWNER_LIST = 'https://api.github.com/repos/ravitejakamalapuram/social-media-publisher/contents/scheduler/platforms'


def get(url):
    with urllib.request.urlopen(url, timeout=20) as r:
        return json.loads(r.read().decode())


class PlatformsSync(unittest.TestCase):
    def test_local_copy_matches_owner(self):
        mine = sorted(n for n in os.listdir(LOCAL) if n.endswith('.json'))
        try:
            theirs = sorted(x['name'] for x in get(OWNER_LIST) if x['name'].endswith('.json'))
            self.assertEqual(mine, theirs, 'the two repos have different platform files: add, rename or delete it in the scheduler first, then here')
            for name in mine:
                with open(os.path.join(LOCAL, name), encoding='utf-8') as f:
                    local = json.load(f)
                self.assertEqual(local, get(OWNER + name), f'platforms/{name} differs from social-media-publisher scheduler/platforms/{name}: change it there first, then copy it here')
        except urllib.error.HTTPError as e:
            self.fail(f'owner copy answered {e.code}: {e.url}')
        except (urllib.error.URLError, TimeoutError, OSError) as e:
            if os.environ.get('CI'):
                self.fail(f'owner copy not reachable on CI: {e}')
            self.skipTest(f'owner copy not reachable: {e}')


if __name__ == '__main__':
    unittest.main()
