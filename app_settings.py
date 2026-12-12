"""Remembers our choices between two runs of the program."""
import json
import os

from app_paths import user_data_folder


class AppSettings:
    """A small dictionary that is saved in a JSON file.

    It remembers the study plan numbers, the break activity and the
    favorite song.
    """

    # the values we use when nothing was saved yet
    DEFAULTS = {
        "study_minutes": "25",
        "rest_minutes": "5",
        "total_hours": "3",
        "break_activity": "mix",
        "favorite_song": None,
        "volume": 70,
        "meow_volume": 70,
        "mute_effects": False,
        "cat_name": "\u0644\u0648\u0633\u064a",
        "cat_color": None,
        "journal": None,
    }

    def __init__(self, path=None):
        if path is None:
            path = os.path.join(user_data_folder(), "settings.json")
        self.path = path
        self.values = dict(self.DEFAULTS)
        self.load()

    def get(self, key):
        return self.values.get(key)

    def set(self, key, value):
        self.values[key] = value
        self.save()

    def load(self):
        try:
            with open(self.path, "r", encoding="utf-8") as file:
                data = json.load(file)
            if not isinstance(data, dict):
                return
            for key in self.DEFAULTS:
                if key in data:
                    self.values[key] = data[key]
        except (OSError, ValueError, TypeError):
            pass    # no file yet, or the file is broken: use the defaults

    def save(self):
        temporary_path = os.fspath(self.path) + ".tmp"
        try:
            with open(temporary_path, "w", encoding="utf-8") as file:
                json.dump(self.values, file, indent=4)
            os.replace(temporary_path, self.path)
        except OSError:
            pass    # not being able to save is not a reason to crash
