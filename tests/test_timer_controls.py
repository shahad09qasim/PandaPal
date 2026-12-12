import unittest

from study_session import StudySession


class TimerControlsTest(unittest.TestCase):
    def setUp(self):
        self.session = StudySession()
        self.session.start(1, 1, 2 / 60, "mix")

    def test_pause_freezes_focus_time_and_progress(self):
        self.session.tick(15)
        self.session.toggle_pause()
        self.session.tick(100)
        self.session.finish_block()
        self.assertEqual(self.session.seconds_left, 45)
        self.assertEqual(self.session.progress, 25)
        self.assertEqual(self.session.focus_seconds, 15)
        self.session.toggle_pause()
        self.session.tick(50)
        self.assertEqual(self.session.status, "overtime")
        self.assertEqual(self.session.late_seconds, 5)
        self.assertEqual(self.session.focus_seconds, 65)

    def test_break_and_reset(self):
        self.session.tick(12)
        self.session.finish_block()
        self.session.tick(65)
        self.assertEqual(self.session.status, "waiting")
        self.assertEqual(self.session.late_seconds, 5)
        self.assertEqual(self.session.focus_seconds, 12)
        self.assertEqual(self.session.completed_blocks, 1)
        self.session.resume()
        self.session.finish_block()
        self.assertEqual(self.session.progress, 100)
        self.session.reset()
        self.assertEqual(self.session.progress, 0)
        self.assertEqual(self.session.completed_blocks, 0)

    def test_invalid_durations_preserve_current_plan(self):
        for invalid in (float("nan"), float("inf"), 0.001):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                self.session.start(invalid, 1, 1, "play")
        self.assertEqual(self.session.blocks, [60, 60])
