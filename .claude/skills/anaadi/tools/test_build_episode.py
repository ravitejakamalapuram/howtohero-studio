# python3 -m unittest tools/test_build_episode.py  (from the anaadi skill folder)
import os, sys, unittest
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_episode import cta, next_label, part_errors, safe_zone_warnings

PART = {'episode': {'label': 'భాగం 6', 'title': 'కోపం నుంచి పుట్టినవాడు'},
        'part': {'stakes': 'Brahma\'s anger becomes a fierce being', 'cliffhanger': 'why Rudra later turns on Brahma'}}
LINES = [{'id': 0, 'te': 'బ్రహ్మకు కోపం వచ్చింది.'}, {'id': 1, 'te': 'ఎలా? ఎందుకు?'}]


class CardRules(unittest.TestCase):
    def test_a_title_card_without_label_and_title_is_refused(self):
        errs = part_errors({'kind': 'numbers', 'episode': {'followFor': 'x'}}, LINES)
        self.assertTrue(any('undefined' in e for e in errs))
        self.assertEqual(part_errors({'kind': 'numbers', 'episode': {'followFor': 'x', 'noCard': True}}, LINES), [])
        self.assertEqual(part_errors({'kind': 'numbers', 'episode': {'label': '', 'title': '', 'followFor': 'x'}}, LINES), [])

    def test_follow_for_must_not_repeat_the_follow_words(self):
        errs = part_errors({'kind': 'numbers', 'episode': {'noCard': True, 'followFor': 'మరిన్ని కోసం Follow అవ్వండి'}}, LINES)
        self.assertTrue(any('followFor' in e for e in errs))


class PartRules(unittest.TestCase):
    def test_a_part_with_stakes_and_cliffhanger_passes_and_asks_for_the_next_part(self):
        self.assertEqual(part_errors(PART, LINES), [])
        self.assertEqual(cta(PART), 'భాగం 7 కోసం Follow అవ్వండి')
        self.assertEqual(next_label('Part 11'), 'Part 12')
        self.assertEqual(next_label('సీజన్ 2 భాగం 6'), 'సీజన్ 2 భాగం 7')
        self.assertTrue(part_errors(dict(PART, part='x'), LINES))

    def test_a_part_with_a_comment_keyword_asks_for_that_comment(self):
        part = dict(PART, part=dict(PART['part'], commentKeyword='నచికేత'))
        self.assertEqual(cta(part), "భాగం 7 కావాలంటే comment లో 'నచికేత' అని రాయండి")

    def test_a_part_without_stakes_or_cliffhanger_is_refused(self):
        errs = part_errors({'episode': PART['episode']}, LINES)
        self.assertTrue(any('part.stakes' in e for e in errs) and any('part.cliffhanger' in e for e in errs))
        self.assertTrue(any('Numbers reel' in e for e in errs))

    def test_a_spoken_ask_is_refused(self):
        errs = part_errors(PART, LINES + [{'id': 2, 'te': 'భాగం 7 కోసం ఫాలో అవ్వండి'}])
        self.assertEqual(len(errs), 1)
        self.assertIn('script line 2', errs[0])

    def test_a_label_without_a_number_is_refused(self):
        self.assertTrue(any('episode.label' in e for e in part_errors(dict(PART, episode={'label': 'భాగం'}), LINES)))

    def test_a_numbers_reel_needs_no_stakes_and_asks_only_for_a_follow(self):
        num = {'kind': 'numbers', 'episode': {'label': 'సంఖ్యలు', 'title': 'బ్రహ్మకు ఒక్క రోజు', 'followFor': 'మరిన్ని లోహాల కథల'}}
        self.assertEqual(part_errors(num, LINES), [])
        self.assertEqual(cta(num), 'మరిన్ని లోహాల కథల కోసం Follow అవ్వండి')

    def test_a_standalone_part_asks_to_follow_for_more_not_for_the_next_part(self):
        sa = dict(PART, episode={'label': 'భాగం 1', 'title': 'x', 'followFor': 'మరిన్ని నాగుల కథల', 'standalone': True})
        self.assertEqual(part_errors(sa, LINES), [])
        self.assertEqual(cta(sa), 'మరిన్ని నాగుల కథల కోసం Follow అవ్వండి')
        nolabel = dict(sa, episode={'label': 'నాగ కథ', 'title': 'x', 'followFor': 'మరిన్ని', 'standalone': True})
        self.assertEqual(part_errors(nolabel, LINES), [])

    def test_a_standalone_needs_follow_for_and_refuses_a_comment_keyword(self):
        sa = dict(PART, episode={'label': 'భాగం 1', 'title': 'x', 'standalone': True})
        self.assertTrue(any('followFor' in e for e in part_errors(sa, LINES)))
        kw = dict(PART, episode={'label': 'భాగం 1', 'title': 'x', 'followFor': 'మరిన్ని', 'standalone': True}, part=dict(PART['part'], commentKeyword='నాగ'))
        self.assertTrue(any('commentKeyword' in e for e in part_errors(kw, LINES)))
        self.assertEqual(cta(kw), 'మరిన్ని కోసం Follow అవ్వండి')

    def test_a_numbers_reel_must_say_why_to_follow(self):
        num = {'kind': 'numbers', 'episode': {'label': 'సంఖ్యలు', 'title': 'బ్రహ్మకు ఒక్క రోజు'}}
        self.assertTrue(any('followFor' in e for e in part_errors(num, LINES)))


if __name__ == '__main__':
    unittest.main()


class SafeZone(unittest.TestCase):
    def test_a_caption_inside_the_safe_rows_passes(self):
        self.assertEqual(safe_zone_warnings([[1200, 1420]], ['a']), [])

    def test_a_caption_reaching_the_bottom_edge_or_top_edge_is_flagged(self):
        w = safe_zone_warnings([[1300, 1630], [100, 400]], ['low', 'high'])
        self.assertEqual(len(w), 2)
        self.assertIn('low', w[0])

