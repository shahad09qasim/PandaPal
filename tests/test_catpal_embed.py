"""Tests for the CatPal part and for the saved settings."""
import hashlib
import os
import tempfile
import unittest

from app_settings import AppSettings
from catpal.mood_manager import MoodManager

PROJECT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# The "fingerprints" (SHA-256) of the files we promised NOT to change.
# If somebody edits one of these files, the test below fails.
UNTOUCHED_FILES = {
    "animation.py":
        "3ac03b1d2d53dd240d7ca122795426419af5a8ee9e6ec83efb2764295366bf92",
    "catpal/main.py":
        "5c1202d2b23b1f2586e543a9701fa8addd0a41745ce871e77e4d3e277fbe7206",
    "catpal/mood_manager.py":
        "8926269a2a5b63f077b8427dbb2ea9e8b29cb5ff0c2b4528e431a7bb8c2898c8",
    "catpal/music_player.py":
        "a2c89beeb6ccc041a520327a2fd79266c5550f821b685664cef3e423d55e9d70",
}


class UntouchedFilesTest(unittest.TestCase):

    def test_teammate_and_original_files_are_unchanged(self):
        for name, expected in UNTOUCHED_FILES.items():
            path = os.path.join(PROJECT, *name.split("/"))
            with open(path, "rb") as file:
                found = hashlib.sha256(file.read()).hexdigest()
            self.assertEqual(found, expected, name + " was changed!")


class MoodManagerTest(unittest.TestCase):
    """We use the teammate's class as it is, so we only check how we use it."""

    def test_answers(self):
        cat = MoodManager()
        cat.set_mood("happy")
        self.assertIn("Yay", cat.get_response())
        cat.set_mood("tired")
        self.assertIn("rest", cat.get_response())

    def test_music_is_suggested_when_not_happy(self):
        cat = MoodManager()
        cat.set_mood("happy")
        self.assertFalse(cat.suggest_music())
        for mood in ("sad", "stressed", "tired", "angry"):
            cat.set_mood(mood)
            self.assertTrue(cat.suggest_music(), mood)

    def test_unknown_mood_is_refused(self):
        cat = MoodManager()
        with self.assertRaises(ValueError):
            cat.set_mood("hungry")


class AppSettingsTest(unittest.TestCase):

    def test_values_are_saved_and_loaded(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "settings.json")
            first = AppSettings(path)
            first.set("study_minutes", "50")
            first.set("favorite_song", "assets/music/lofi_study.mp3")

            second = AppSettings(path)                  # like starting again
            self.assertEqual(second.get("study_minutes"), "50")
            self.assertEqual(second.get("favorite_song"),
                             "assets/music/lofi_study.mp3")
            self.assertEqual(second.get("rest_minutes"), "5")   # the default

    def test_a_broken_file_gives_the_defaults(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "settings.json")
            with open(path, "w") as file:
                file.write("{ this is not json")
            settings = AppSettings(path)
            self.assertEqual(settings.get("study_minutes"), "25")


if __name__ == "__main__":
    unittest.main()
