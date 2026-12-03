"""Run with: python3 -B -m unittest publisher/test_learn.py"""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from learn import lever_table, shared, skipped, stayed, watch_lines


def video(hook, skip=None, engaged=None, end='follow', shares=None, views=1000):
    return {'hookPattern': hook, 'opening': 'big-subject', 'endCard': end,
            'metrics': {'instagram': {'d7': views, 'watch': {'skipRate': skip, 'shares': shares, 'views': views, 'day': 7}},
                        'youtube': {'d7': views, 'watch': {'engagedViews': engaged, 'views': views, 'day': 7}}}}


class Watch(unittest.TestCase):
    def test_measures(self):
        self.assertEqual(skipped(video('claim', skip=62)), 62)
        self.assertIsNone(skipped({'metrics': {'instagram': {'d7': 5}}}))
        self.assertEqual(stayed(video('claim', engaged=330)), 33)
        self.assertIsNone(stayed(video('claim', engaged=5, views=0)))
        self.assertEqual(shared(video('claim', shares=4)), 4)

    def test_a_shape_is_ranked_only_with_enough_videos_and_best_first(self):
        datas = [video('claim', skip=60, engaged=200) for _ in range(8)] + [video('open-loop', skip=45, engaged=400) for _ in range(8)]
        datas += [video('number', skip=10, engaged=900) for _ in range(7)]
        lines = watch_lines(datas)
        self.assertIn('Left in the first 3 s on Instagram (skip rate), by hookPattern: open-loop 45 (8), claim 60 (8)', lines)
        self.assertIn('Stayed to watch on YouTube, by hookPattern: open-loop 40% (8), claim 20% (8)', lines)
        self.assertFalse(any('number' in l for l in lines))

    def test_end_cards_are_ranked_by_shares(self):
        datas = [video('claim', end='follow', shares=1) for _ in range(8)] + [video('claim', end='send', shares=5) for _ in range(8)]
        self.assertIn('Instagram shares per 1,000 views, by endCard: send 5.0 (8), follow 1.0 (8)', watch_lines(datas))

    def test_no_data_says_so(self):
        self.assertEqual(len(watch_lines([{'hookPattern': 'claim'}])), 1)
        self.assertIn('not enough data', watch_lines([])[0])

    def test_the_new_parts_are_levers_on_views_too(self):
        rows = [(video('claim'), 0.1, None)] * 8
        t = lever_table(rows)
        self.assertEqual(t['opening']['big-subject'][0], 8)
        self.assertEqual(t['endCard']['follow'][0], 8)


if __name__ == '__main__':
    unittest.main()


class CarouselPilot(unittest.TestCase):
    def test_carousel_is_compared_with_the_same_videos_reels(self):
        import learn
        w = lambda saves, shares, views: {'watch': {'saves': saves, 'shares': shares, 'views': views}}
        d = {'metrics': {'instagram': w(2, 1, 1000), 'carousel': w(12, 3, 500)}}
        self.assertIsNone(learn.carousel_line([{'metrics': {'instagram': w(2, 1, 1000)}}]))
        line = learn.carousel_line([d])
        self.assertIn('saves per 1,000 views 24.0 vs 2.0', line)
        self.assertIn('shares 6.0 vs 1.0', line)


class Experiment(unittest.TestCase):
    def test_arms_are_compared_with_the_control(self):
        import learn
        w = lambda skip, ms, views, shares=0: {'metrics': {'instagram': {'watch': {'skipRate': skip, 'avgWatchTime': ms, 'views': views, 'shares': shares, 'saves': 0}}}}
        exp = {'id': 'x', 'start': '2026-12-04', 'quota': 7}
        ctl = dict(w(55, 8000, 1000, 2), postedAt='2026-12-05T14:00:00+00:00')
        old = dict(w(10, 30000, 1000), postedAt='2026-12-01T14:00:00+00:00')  # before the start: not the control
        news = dict(w(10, 30000, 1000), postedAt='2026-12-05T14:00:00+00:00', kind='news')
        e1 = dict(w(40, 9000, 1000, 3), postedAt='2026-12-05T14:00:00+00:00', experiment='E1')
        e3 = dict(w(50, 9000, 1000, 0), postedAt='2026-12-05T14:00:00+00:00', experiment='E3')
        line = learn.experiment_line([ctl, old, news, e1, e3], exp)
        self.assertIn('control (1): skip 55%, watch 8.0 s, shares+saves 2.0/1k', line)
        self.assertIn('E1 (1): skip 40%, watch 9.0 s, shares+saves 3.0/1k WINS', line)
        self.assertIn('E3 (1): skip 50%, watch 9.0 s, shares+saves 0.0/1k.', line)
        self.assertNotIn('E3 (1): skip 50%, watch 9.0 s, shares+saves 0.0/1k WINS', line)
        self.assertIsNone(learn.experiment_line([ctl], None))
