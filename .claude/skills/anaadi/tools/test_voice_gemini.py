# python3 -m unittest test_voice_gemini.py  (from the anaadi tools folder)
import datetime, json, os, sys, tempfile, unittest
from unittest import mock
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import voice_gemini as vg

DAILY = (429, {'error': {'code': 429, 'details': [{'violations': [{'quotaId': 'GenerateRequestsPerDayPerProjectPerModel-FreeTier'}]}]}})
MINUTE = (429, {'error': {'code': 429, 'details': [{'violations': [{'quotaId': 'GenerateRequestsPerMinutePerProjectPerModel-FreeTier'}]}]}})
AUDIO = (200, {'candidates': [{'content': {'parts': [{'inlineData': {'data': '', 'mimeType': 'audio/L16'}}]}}]})


class Base(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        vg.QUEUE = os.path.join(self.dir, 'voice-queue.json')
        self.env = mock.patch.dict(os.environ, {'GEMINI_API_KEYS': 'kA, kB', 'GEMINI_API_KEY': 'from-proxy'})
        self.env.start()
        self.nap = mock.patch.object(vg.time, 'sleep', lambda s: None); self.nap.start()

    def tearDown(self):
        self.env.stop(); self.nap.stop()

    def episode(self, name, n_lines, n_done=0):
        ep = os.path.join(self.dir, name)
        os.makedirs(ep + '/wav')
        json.dump([{'id': i, 'te': 'లైన్'} for i in range(n_lines)], open(ep + '/script.json', 'w'))
        for i in range(n_done): open(f'{ep}/wav/{i}.wav', 'w').close()
        return ep


class Keys(Base):
    def test_proxy_key_first_then_extra_keys_once_each(self):
        with mock.patch.dict(os.environ, {'GEMINI_API_KEYS': 'kA,kB,kA,'}):
            self.assertEqual(vg.keys(), ['proxy', 'kA', 'kB'])

    def test_a_spent_key_moves_to_the_next_and_is_remembered(self):
        answers = iter([DAILY, AUDIO])
        calls = []
        def post(model, body, key):
            calls.append(key); return next(answers)
        with mock.patch.object(vg, 'post', post):
            self.assertIsNotNone(vg.speak('x', 'm', 'v'))
        self.assertEqual(calls, ['proxy', 'kA'])
        self.assertEqual(vg.spent_today(), {'proxy/m'})
        with mock.patch.object(vg, 'post', lambda m, b, k: calls.append(k) or AUDIO):
            vg.speak('x', 'm', 'v')
        self.assertEqual(calls[-1], 'kA')        # the spent proxy key is not asked again today
        with mock.patch.object(vg, 'post', lambda m, b, k: calls.append(k) or AUDIO):
            vg.speak('x', 'other-model', 'v')
        self.assertEqual(calls[-1], 'proxy')     # ...but it still has takes on another model

    def test_spent_keys_are_stored_by_fingerprint_not_the_key(self):
        with mock.patch.object(vg, 'post', lambda m, b, k: DAILY if k == 'kA' else AUDIO):
            vg.mark_spent('kA', 'm')
        self.assertNotIn('kA', open(vg._spent_path()).read())

    def test_all_keys_spent_raises(self):
        with mock.patch.object(vg, 'post', lambda m, b, k: DAILY):
            with self.assertRaises(vg.AllKeysSpent): vg.speak('x', 'm', 'v')

    def test_a_per_minute_limit_waits_on_the_same_key(self):
        answers = iter([MINUTE, AUDIO]); calls = []; waits = []
        with mock.patch.object(vg, 'post', lambda m, b, k: calls.append(k) or next(answers)):
            vg.speak('x', 'm', 'v', sleep=waits.append)
        self.assertEqual(calls, ['proxy', 'proxy'])
        self.assertEqual(waits, [65])
        self.assertEqual(vg.spent_today(), set())

    def test_an_invalid_key_is_skipped_but_not_remembered_and_a_bad_request_stops(self):
        bad = (400, {'error': {'code': 400, 'details': [{'reason': 'API_KEY_INVALID'}]}})
        answers = iter([AUDIO])
        with mock.patch.object(vg, 'post', lambda m, b, k: bad if k == 'proxy' else next(answers)):
            self.assertIsNotNone(vg.speak('x', 'm', 'v'))
        self.assertEqual(vg.spent_today(), set())
        with mock.patch.object(vg, 'post', lambda m, b, k: (403, {'error': {'code': 403}})):
            with self.assertRaises(SystemExit): vg.speak('x', 'm', 'v')   # every key refused: stop, spend nothing
        self.assertEqual(vg.spent_today(), set())
        with mock.patch.object(vg, 'post', lambda m, b, k: (400, {'error': {'code': 400, 'message': 'too long'}})):
            with self.assertRaises(SystemExit): vg.speak('x', 'm', 'v')

    def test_the_day_resets_at_pacific_midnight(self):
        t = datetime.datetime(2026, 12, 3, 7, 59, tzinfo=datetime.timezone.utc)
        self.assertEqual(vg.pacific_day(t), '2026-12-02')
        self.assertEqual(vg.pacific_day(t + datetime.timedelta(minutes=1)), '2026-12-03')


class Queue(Base):
    def test_earliest_post_date_first_and_finished_episodes_drop_out(self):
        late = self.episode('dikpalaka', 3); early = self.episode('patralu', 5, 2); done = self.episode('bhedalu', 2, 2)
        vg.add(late, '2027-01-03'); vg.add(early, '2026-12-12'); vg.add(done, '2026-12-08')
        self.assertEqual([e['ep'] for e in vg.order()], [early, late])

    def test_re_adding_an_episode_updates_it(self):
        ep = self.episode('a', 1)
        vg.add(ep, '2026-12-20'); vg.add(ep, '2026-12-19', 'm2', 'Puck')
        q = vg.load_queue()
        self.assertEqual(len(q), 1)
        self.assertEqual((q[0]['postDate'], q[0]['model'], q[0]['voice']), ('2026-12-19', 'm2', 'Puck'))

    def test_an_entry_dropped_by_another_thread_is_written_again(self):
        a = self.episode('a', 1); b = self.episode('b', 1)
        vg.add(a, '2026-12-10')
        real = vg.write_json; first = []
        def racing(path, q):
            real(path, q)
            if not first: first.append(1); real(path, [e for e in q if e['ep'] != b])   # another thread's stale write
        with mock.patch.object(vg, 'write_json', racing): vg.add(b, '2026-12-11')
        self.assertEqual([e['ep'] for e in vg.load_queue()], [a, b])

    def test_a_bad_date_is_refused(self):
        with self.assertRaises(ValueError): vg.add(self.episode('a', 1), '19 Dec')

    def test_run_records_in_order_and_stops_when_keys_run_out(self):
        a = self.episode('a', 1); b = self.episode('b', 1)
        vg.add(b, '2026-12-29'); vg.add(a, '2026-12-19')
        seen = []
        def record(ep, *rest):
            seen.append(ep)
            if ep == b: raise vg.AllKeysSpent('spent')
            open(ep + '/wav/0.wav', 'w').close()
        with mock.patch.object(vg, 'record', record), self.assertRaises(SystemExit):
            vg.run()
        self.assertEqual(seen, [a, b])
        self.assertFalse(os.path.exists(vg._lock()))   # the lock is freed

    def test_a_used_up_model_skips_to_episodes_on_another_model(self):
        a = self.episode('a', 1); b = self.episode('b', 1); c = self.episode('c', 1)
        vg.add(a, '2026-12-10'); vg.add(b, '2026-12-11', 'other-model'); vg.add(c, '2026-12-12')
        seen = []
        def record(ep, model, *rest):
            seen.append(ep)
            if model == vg.MODEL: raise vg.AllKeysSpent('spent')
            open(ep + '/wav/0.wav', 'w').close()
        with mock.patch.object(vg, 'record', record), self.assertRaises(SystemExit):
            vg.run()
        self.assertEqual(seen, [a, b])                  # c waits: its model is used up
        self.assertEqual(vg.missing(b), 0)

    def test_a_second_run_waits_for_the_first(self):
        self.assertTrue(vg.take_lock())
        with mock.patch.object(vg, 'TOKEN', 'other'):
            with self.assertRaises(SystemExit): vg.run()
            self.assertTrue(os.path.isdir(vg._lock()))     # the waiting run leaves the owner's lock alone
            os.utime(vg._lock(), (0, 0))                    # the first run died long ago
            self.assertTrue(vg.take_lock())
        vg.release_lock()                                   # the dead run cannot remove the new owner's lock
        self.assertTrue(os.path.isdir(vg._lock()))

    def test_an_episode_added_during_a_run_is_recorded_and_a_bad_line_skips_its_episode(self):
        a = self.episode('a', 1); b = self.episode('b', 1); c = self.episode('c', 1)
        vg.add(a, '2026-12-10'); vg.add(b, '2026-12-11')
        seen = []
        def record(ep, *rest):
            seen.append(ep)
            if ep == a: raise vg.BadLine('bad')
            if ep == b: vg.add(c, '2026-12-12')
            open(ep + '/wav/0.wav', 'w').close()
        with mock.patch.object(vg, 'record', record), self.assertRaises(SystemExit):
            vg.run()
        self.assertEqual(seen, [a, b, c])

    def test_a_broken_queue_file_is_not_overwritten(self):
        open(vg.QUEUE, 'w').write('[{"ep"')
        with self.assertRaises(ValueError): vg.add(self.episode('a', 1), '2026-12-10')
        self.assertEqual(open(vg.QUEUE).read(), '[{"ep"')


if __name__ == '__main__':
    unittest.main()
