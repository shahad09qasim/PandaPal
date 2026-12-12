"""Tests for the study plan logic (no windows needed)."""
import unittest

from study_session import StudySession


class StudySessionTest(unittest.TestCase):

    def test_three_hours_with_25_minute_blocks(self):
        session = StudySession()
        session.start(25, 5, 3, "mix")
        self.assertEqual(len(session.blocks), 8)
        self.assertEqual(session.blocks[0], 25 * 60)
        self.assertEqual(session.blocks[-1], 5 * 60)      # the last block is short
        self.assertEqual(sum(session.blocks), 3 * 3600)

    def test_cat_studies_while_the_block_runs(self):
        session = StudySession()
        session.start(1, 1, 0.05, "sleep")
        self.assertEqual(session.status, "studying")
        self.assertEqual(session.get_cat_state(), "study")

    def test_cat_gets_angry_when_the_block_runs_over(self):
        session = StudySession()
        session.start(1, 1, 0.05, "sleep")
        for _ in range(60):
            session.tick()
        self.assertEqual(session.status, "overtime")
        self.assertEqual(session.get_cat_state(), "angry")

    def test_finishing_a_block_starts_the_break(self):
        session = StudySession()
        session.start(1, 1, 0.05, "sleep")
        session.finish_block()
        self.assertEqual(session.status, "resting")
        self.assertEqual(session.get_cat_state(), "sleep")

    def test_cat_gets_angry_when_the_break_runs_over(self):
        session = StudySession()
        session.start(1, 1, 0.05, "play")
        session.finish_block()
        for _ in range(60):
            session.tick()
        self.assertEqual(session.status, "waiting")
        self.assertEqual(session.get_cat_state(), "angry")
        session.resume()
        self.assertEqual(session.status, "studying")
        self.assertEqual(session.block_number, 2)

    def test_cat_is_happy_after_the_last_block(self):
        session = StudySession()
        session.start(1, 1, 0.01, "sleep")                # a single short block
        session.finish_block()
        self.assertEqual(session.status, "finished")
        self.assertEqual(session.get_cat_state(), "happy")

    def test_mix_takes_turns_between_sleep_and_play(self):
        session = StudySession()
        session.start(1, 1, 0.05, "mix")
        session.finish_block()
        self.assertEqual(session.get_cat_state(), "sleep")   # break after block 1
        session.resume()
        session.finish_block()
        self.assertEqual(session.get_cat_state(), "play")    # break after block 2


if __name__ == "__main__":
    unittest.main()
