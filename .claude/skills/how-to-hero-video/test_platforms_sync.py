"""platforms/*.json here must equal the owner's copy in social-media-publisher (scheduler/platforms). The scheduler posts
with those limits and times, so it owns them: change them there first, then copy the file here (card_check.py and the
build read this copy). A network failure skips the check; a real difference fails it."""
import json
import os
import unittest
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
LOCAL = os.path.join(HERE, '..', '..', '..', 'platforms')
OWNER = 'https://raw.githubusercontent.com/ravitejakamalapuram/social-media-publisher/main/scheduler/platforms/'


class PlatformsSync(unittest.TestCase):
    def test_local_copy_matches_owner(self):
        names = sorted(n for n in os.listdir(LOCAL) if n.endswith('.json'))
        self.assertTrue(names)
        for name in names:
            with open(os.path.join(LOCAL, name), encoding='utf-8') as f:
                mine = json.load(f)
            try:
                with urllib.request.urlopen(OWNER + name, timeout=20) as r:
                    theirs = json.loads(r.read().decode())
            except (urllib.error.URLError, TimeoutError, OSError) as e:
                self.skipTest(f'owner copy not reachable: {e}')
            self.assertEqual(mine, theirs, f'platforms/{name} differs from social-media-publisher scheduler/platforms/{name}: change it there first, then copy it here')


if __name__ == '__main__':
    unittest.main()
