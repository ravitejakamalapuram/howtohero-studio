# python3 -m unittest test_gemini_image.py  (from the anaadi tools folder)
import base64, os, sys, tempfile, unittest
from unittest import mock
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import voice_gemini as vg, gemini_image as gi

NOQUOTA = (429, {'error': {'message': 'Quota exceeded ... limit: 0, model: x'}})
IMG = (200, {'candidates': [{'content': {'parts': [{'inlineData': {'data': base64.b64encode(b'PNG').decode()}}]}}]})


class T(unittest.TestCase):
    def setUp(self):
        vg.QUEUE = os.path.join(tempfile.mkdtemp(), 'q.json')
        mock.patch.dict(os.environ, {'GEMINI_API_KEYS': 'kA', 'GEMINI_API_KEY': 'p'}).start()
        self.addCleanup(mock.patch.stopall)

    def test_skips_a_key_without_image_quota(self):
        seen = []
        def post(m, b, k): seen.append(k); return NOQUOTA if k == 'proxy' else IMG
        with mock.patch.object(vg, 'post', post):
            self.assertEqual(gi.generate('x'), b'PNG')
        self.assertEqual(seen, ['proxy', 'kA'])

    def test_all_keys_without_quota_raises(self):
        with mock.patch.object(vg, 'post', lambda m, b, k: NOQUOTA):
            with self.assertRaises(vg.AllKeysSpent): gi.generate('x')
