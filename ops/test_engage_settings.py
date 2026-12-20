import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import engage_settings as es


class EngageSettings(unittest.TestCase):
    def test_starts_off_and_nothing_is_left(self):
        caps = es.merged({})
        self.assertFalse(caps['enabled'])
        self.assertEqual(es.left(caps, {}), {k: 0 for k in es.CAPS})

    def test_likers_are_off_by_default(self):
        self.assertEqual(es.merged({})['followLikersPerDay'], 0)

    def test_card_fits_the_inbox_limits(self):
        card = es.declare()
        self.assertLessEqual(len(card), 40)
        for s in card:
            if s['type'] == 'int':
                self.assertTrue(s['min'] <= s['default'] <= s['max'], s['key'])

    def test_enabled_left_is_cap_minus_done(self):
        caps = es.merged({'enabled': True, 'heartsPerDay': 20})
        self.assertEqual(es.left(caps, {'heartsPerDay': 7, 'followBackPerDay': 99})['heartsPerDay'], 13)
        self.assertEqual(es.left(caps, {'followBackPerDay': 99})['followBackPerDay'], 0)

    def test_bad_values_fall_back_and_gap_is_ordered(self):
        caps = es.merged({'enabled': 'yes', 'heartsPerDay': 'x', 'minGapSeconds': 100, 'maxGapSeconds': 50})
        self.assertFalse(caps['enabled'])
        self.assertEqual(caps['heartsPerDay'], 30)
        self.assertEqual(caps['maxGapSeconds'], 100)


if __name__ == '__main__':
    unittest.main()
