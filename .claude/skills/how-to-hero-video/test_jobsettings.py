import json
import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jobsettings as js


class JobSettings(unittest.TestCase):
    def test_card_is_declared_from_flow_json(self):
        flow = js.load_flow()
        card = {x['key']: x for x in js.declare()}
        self.assertEqual(card['maxQueueDays']['default'], flow['build']['maxQueueDays'])
        self.assertEqual(card['fixesPerRun']['default'], flow['fix']['maxPerRun'])
        self.assertEqual(card['mixCuriosity']['default'], flow['scout']['mix']['curiosity'])
        self.assertLessEqual(len(card), 40)  # the Inbox takes at most 40 settings per app
        for x in card.values():
            if x['type'] == 'int':
                self.assertTrue(x['min'] <= x['default'] <= x['max'], x['key'])

    def test_owner_values_override_flow_json(self):
        flow = js.merged({'maxQueueDays': 3, 'buildPaused': True, 'mixFact': 5, 'docDay': 'Monday', 'unknown': 9})
        self.assertEqual((flow['build']['maxQueueDays'], flow['build']['paused']), (3, True))
        self.assertEqual((flow['scout']['mix']['fact'], flow['scout']['docDay']), (5, 'Monday'))
        self.assertNotIn('unknown', flow['build'])
        self.assertEqual(js.merged({})['build'], js.load_flow()['build'])

    def test_main_declares_the_card_before_reading_values(self):
        calls = []

        def run(cmd, **kw):
            body = json.loads(cmd[2])
            calls.append(body['action'])
            out = json.dumps({'apps': {js.APP: {'values': {}}}}) if body['action'] == 'settings' else '{}'
            return mock.Mock(stdout=out)

        with mock.patch.object(js.subprocess, 'run', run), mock.patch('builtins.print'):
            js.main()
        self.assertEqual(calls, ['declareSettings', 'settings'])

    def test_a_failed_declare_does_not_stop_the_job(self):
        def run(cmd, **kw):
            if json.loads(cmd[2])['action'] == 'declareSettings':
                raise OSError('down')
            return mock.Mock(stdout=json.dumps({'apps': {js.APP: {'values': {'maxQueueDays': 4}}}}))

        out = []
        with mock.patch.object(js.subprocess, 'run', run), mock.patch('builtins.print', lambda *a, **k: out.append(a[0])):
            js.main()
        self.assertEqual(json.loads(out[-1])['build']['maxQueueDays'], 4)


if __name__ == '__main__':
    unittest.main()
