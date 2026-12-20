import datetime as dt
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import thumbnail_choice as tc


def video(id, title='Ep 1 · Lokas', status='approved', **data):
    return {'id': id, 'type': 'video', 'status': status, 'title': title, 'data': {'meta': {'youtube': {'title': title}}, 'channel': 'anaadi', **data}}


def thumb(id, target, status, note='', **data):
    return {'id': id, 'type': 'thumbnail', 'status': status, 'note': note, 'data': {'target': target, 'thumb': 'NEWFILEID1234', **data}}


class ThumbnailChoice(unittest.TestCase):
    def test_long_form_is_a_title_without_shorts_or_a_doc(self):
        self.assertTrue(tc.is_long(video('a')))
        self.assertFalse(tc.is_long(video('h', channel='how-to-hero')), 'a How To Hero title without the tag is still a Short')
        self.assertFalse(tc.is_long(video('a', 'Ep 1 #shorts')))
        self.assertFalse(tc.is_long(video('a', 'Ep 1 #Shorts')))
        self.assertTrue(tc.is_long({'id': 'd', 'type': 'video', 'data': {'series': 'DOC'}}))
        self.assertFalse(tc.is_long({'id': 'u', 'type': 'video', 'data': {}}), 'unknown is not long')
        self.assertFalse(tc.is_long(video('t', test=True)))
        self.assertFalse(tc.is_long({'id': 'i', 'type': 'idea', 'data': {}}))

    def test_a_long_video_with_no_card_needs_one_and_a_short_does_not(self):
        out = tc.plan([video('a'), video('s', 'Short #shorts')])
        self.assertEqual([m['target'] for m in out['make']], ['a'])
        self.assertEqual(out['make'][0]['newId'], 'thumb-a-1')

    def test_waiting_or_decided_cards_block_a_new_one(self):
        for status in ('pending', 'approved', 'done'):
            self.assertEqual(tc.plan([video('a'), thumb('t1', 'a', status)])['make'], [], status)

    def test_a_rejection_asks_for_round_two_with_its_reason(self):
        out = tc.plan([video('a'), thumb('t1', 'a', 'rejected', 'text too small')])
        self.assertEqual(out['make'][0]['round'], 2)
        self.assertEqual(out['make'][0]['reasons'], ['text too small'])

    def test_stops_after_the_round_limit(self):
        cards = [thumb(f't{i}', 'a', 'rejected', 'no') for i in range(tc.MAX_ROUNDS)]
        out = tc.plan([video('a')] + cards)
        self.assertEqual(out['make'], [])
        self.assertEqual(out['stop'], [{'target': 'a', 'rounds': tc.MAX_ROUNDS}])

    def test_posted_videos_get_no_new_card_but_a_chosen_thumbnail_is_pushed_once(self):
        posted = video('a', status='posted', youtubeAt='2020-01-01T00:00:00+00:00', posted={'youtube': 'https://www.youtube.com/watch?v=abcdefghijk'})
        chosen = thumb('t1', 'a', 'approved', choice='new')
        out = tc.plan([posted, chosen])
        self.assertEqual(out['make'], [])
        self.assertEqual(out['push'], [{'card': 't1', 'target': 'a', 'videoId': 'abcdefghijk', 'thumb': 'NEWFILEID1234'}])
        self.assertEqual(tc.plan([posted, thumb('t1', 'a', 'done', choice='new', pushed=True)])['push'], [])
        self.assertEqual(tc.plan([posted, thumb('t1', 'a', 'done', choice='current')])['push'], [])

    def test_an_uploaded_but_unposted_video_also_gets_its_chosen_thumbnail_pushed(self):
        scheduled = video('a', status='scheduled', posted={'youtube': 'https://youtu.be/abcdefghijk'})
        out = tc.plan([scheduled, thumb('t1', 'a', 'done', choice='new')])
        self.assertEqual(out['push'][0]['videoId'], 'abcdefghijk')
        self.assertEqual(out['make'], [])

    def test_a_video_uploaded_ahead_for_a_later_public_time_still_gets_a_card(self):
        now = dt.datetime(2026, 12, 20, 12, 0, tzinfo=dt.timezone.utc)
        ahead = video('a', status='posted', youtubeAt='2026-12-22T06:00:00+05:30', posted={'youtube': 'https://youtu.be/abcdefghijk'})
        self.assertEqual(tc.plan([ahead], now)['make'][0]['target'], 'a')
        public = video('b', status='posted', youtubeAt='2026-12-13T18:00:00+05:30', posted={'youtube': 'https://youtu.be/abcdefghijk'})
        self.assertEqual(tc.plan([public], now)['make'], [])

    def test_reads_several_inbox_replies_in_one_stream(self):
        text = '{"ok":true,"items":[{"id":"a","type":"video"}]}\n{"ok":true,"items":[{"id":"t","type":"thumbnail"}]}'
        self.assertEqual([i['id'] for i in tc.read_items(text)], ['a', 't'])


if __name__ == '__main__':
    unittest.main()
