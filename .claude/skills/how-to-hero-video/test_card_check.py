import unittest

from card_check import channels, problem

CH = {'anaadi': {'group': 'saga', 'groups': {'lokas': {}}}}


class CardCheck(unittest.TestCase):
    def test_an_unknown_group_is_refused_on_add_update_and_release(self):
        data = {'channel': 'anaadi', 'group': 'puranas'}
        self.assertIn('puranas', problem({'action': 'add', 'type': 'video', 'data': data}, CH))
        self.assertTrue(problem({'action': 'update', 'id': 'x', 'set': {'data': data}}, CH))
        self.assertTrue(problem({'action': 'release', 'id': 'x', 'set': {'type': 'video', 'data': data}}, CH))

    def test_a_series_group_a_missing_group_or_a_one_off_special_passes(self):
        for data in ({'channel': 'anaadi', 'group': 'Lokas', 'episode': 4}, {'channel': 'anaadi', 'episode': '2'},
                     {'channel': 'anaadi', 'group': 'puranas', 'youtubeAt': '2026-12-09T18:00:00+05:30'}):
            self.assertEqual(problem({'action': 'add', 'type': 'video', 'data': data}, CH), '')

    def test_an_unreadable_time_or_a_series_card_without_an_episode_is_refused(self):
        self.assertIn('ISO', problem({'action': 'add', 'type': 'video', 'data': {'channel': 'anaadi', 'group': 'puranas', 'youtubeAt': 'next tuesday'}}, CH))
        self.assertIn('episode', problem({'action': 'add', 'type': 'video', 'data': {'channel': 'anaadi', 'group': 'lokas'}}, CH))
        self.assertEqual(problem({'action': 'update', 'id': 'c', 'set': {'data': {'channel': 'anaadi', 'name': 'Sita'}}}, CH), '')

    def test_other_channels_types_and_actions_are_left_alone(self):
        self.assertEqual(problem({'action': 'add', 'type': 'video', 'data': {'group': 'x'}}, CH), '')
        self.assertEqual(problem({'action': 'add', 'type': 'idea', 'data': {'channel': 'anaadi', 'group': 'x'}}, CH), '')
        self.assertEqual(problem({'action': 'list', 'type': 'video'}, CH), '')

    def test_a_hand_posted_card_may_use_any_group(self):
        data = {'channel': 'anaadi', 'group': 'reel-shiv-manas'}
        self.assertIn('handPost', problem({'action': 'add', 'type': 'video', 'data': data}, CH))
        self.assertEqual(problem({'action': 'add', 'type': 'video', 'data': dict(data, handPost=True)}, CH), '')

    def test_an_idea_summary_the_owner_cannot_read_is_refused(self):
        add = {'action': 'add', 'type': 'idea'}
        self.assertIn('Telegram', problem(dict(add, summary='Plan: anaadi/x/story.md'), CH))
        self.assertIn('Telegram', problem(dict(add, summary='x' * 901), CH))
        self.assertEqual(problem(dict(add, summary='Parikshit meets Kali. Posts Mon 28 Dec.'), CH), '')

    def test_it_reads_the_real_channels(self):
        self.assertIn('anaadi', channels())


if __name__ == '__main__':
    unittest.main()
