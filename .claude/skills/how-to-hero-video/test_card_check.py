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
        for data in ({'channel': 'anaadi', 'group': 'Lokas'}, {'channel': 'anaadi'},
                     {'channel': 'anaadi', 'group': 'puranas', 'youtubeAt': '2026-12-09T18:00:00+05:30'}):
            self.assertEqual(problem({'action': 'add', 'type': 'video', 'data': data}, CH), '')

    def test_other_channels_types_and_actions_are_left_alone(self):
        self.assertEqual(problem({'action': 'add', 'type': 'video', 'data': {'group': 'x'}}, CH), '')
        self.assertEqual(problem({'action': 'add', 'type': 'idea', 'data': {'channel': 'anaadi', 'group': 'x'}}, CH), '')
        self.assertEqual(problem({'action': 'list', 'type': 'video'}, CH), '')

    def test_it_reads_the_real_channels(self):
        self.assertIn('anaadi', channels())


if __name__ == '__main__':
    unittest.main()
