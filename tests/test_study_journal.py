from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from app_settings import AppSettings
from study_journal import StudyJournal


class StudyJournalTest(unittest.TestCase):
    def test_task_and_focus_survive_restart_and_week_rolls_forward(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "settings.json"
            journal = StudyJournal(AppSettings(path), today=lambda: date(2026, 12, 12))
            with self.assertRaises(ValueError):
                journal.add_task(" ")
            task_id = journal.add_task("Review OOP")
            journal.record(focus_seconds=125, sessions=1, task_id=task_id)
            self.assertTrue(journal.complete_task(task_id))
            self.assertFalse(journal.complete_task(task_id))
            journal.add_task("Review diagrams")

            tomorrow = StudyJournal(AppSettings(path), today=lambda: date(2026, 12, 13))
            self.assertEqual(tomorrow.summary(1), (0, 0, 0))
            self.assertEqual(tomorrow.summary(7), (125, 1, 1))
            self.assertEqual(tomorrow.tasks[task_id]["focus"], 125)
            self.assertEqual([task["title"] for _, task in tomorrow.visible_tasks()],
                             ["Review diagrams"])

            next_week = StudyJournal(AppSettings(path), today=lambda: date(2026, 12, 19))
            self.assertEqual(next_week.summary(7), (0, 0, 0))

    def test_deadlines_sort_and_undo_keeps_focus_and_details(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "settings.json"
            today = lambda: date(2026, 12, 12)
            journal = StudyJournal(AppSettings(path), today=today)
            urgent = journal.add_task("Urgent quiz")
            normal = journal.add_task("Normal quiz")
            earlier = journal.add_task("Earlier quiz")
            no_date = journal.add_task("No date")
            journal.update_details(urgent, "2026-12-13", "Urgent")
            journal.update_details(normal, "2026-12-13", "Normal")
            journal.update_details(earlier, "2026-12-12", "Normal")
            with self.assertRaises(ValueError):
                journal.update_details(normal, "2026-02-30", "Normal")
            with self.assertRaises(ValueError):
                journal.update_details(normal, "20261213", "Normal")
            self.assertEqual([key for key, _ in journal.visible_tasks()],
                             [earlier, urgent, normal, no_date])
            self.assertEqual(journal.due_label(journal.tasks[earlier]), "Due today")
            self.assertEqual(journal.due_label(journal.tasks[urgent]), "Due in 1d")
            journal.record(focus_seconds=90, task_id=urgent)
            journal.complete_task(urgent)
            self.assertEqual(journal.summary(1), (90, 0, 1))
            self.assertTrue(journal.undo_complete(urgent))
            self.assertFalse(journal.undo_complete(urgent))
            first = StudyJournal(AppSettings(path), today=today)
            self.assertEqual(first.summary(1), (90, 0, 0))
            self.assertEqual(first.tasks[urgent]["focus"], 90)
            self.assertEqual(first.tasks[urgent]["priority"], "Urgent")
            self.assertEqual(first.tasks[urgent]["due"], "2026-12-13")
            self.assertIsNone(first.tasks[urgent]["completed"])
            first.update_details(urgent, "", "Normal")
            self.assertEqual(first.due_label(first.tasks[urgent]), "No deadline")

    def test_rename_and_delete_keep_historical_totals(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "settings.json"
            today = lambda: date(2026, 12, 12)
            journal = StudyJournal(AppSettings(path), today=today)
            task_id = journal.add_task("Control quiz")
            journal.record(focus_seconds=120, sessions=1, task_id=task_id)
            journal.complete_task(task_id)
            with self.assertRaises(ValueError):
                journal.update_details(task_id, "2026-12-13", "Urgent", title=" ")
            self.assertEqual(journal.tasks[task_id]["title"], "Control quiz")
            self.assertTrue(journal.update_details(task_id, "2026-12-13", "Urgent",
                                                   title="  Control revision  "))
            reloaded = StudyJournal(AppSettings(path), today=today)
            self.assertEqual(reloaded.tasks[task_id]["title"], "Control revision")
            self.assertEqual(reloaded.tasks[task_id]["focus"], 120)
            self.assertTrue(reloaded.delete_task(task_id))
            self.assertFalse(reloaded.delete_task(task_id))
            self.assertFalse(reloaded.update_details(task_id, "", "Normal", title="Other"))
            after_delete = StudyJournal(AppSettings(path), today=today)
            self.assertEqual(after_delete.visible_tasks(), [])
            self.assertEqual(after_delete.summary(1), (120, 1, 1))
