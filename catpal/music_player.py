import pygame
import json
from pathlib import Path

class MusicPlayer:

    def __init__(self):
        self.__favorite_song = None
        pygame.mixer.init()
        self.__settings_file = Path(__file__).resolve().parent / "data" / "music_settings.json"
        self.load_settings()

    def set_favorite_song(self, song_path):
        self.__favorite_song = song_path
        self.save_settings()

    def get_favorite_song(self):
        if not self.__favorite_song:
            return None

        song_path = Path(self.__favorite_song)

        if not song_path.is_absolute():
            song_path = self.__settings_file.parent.parent / song_path

        if song_path.is_file():
            return str(song_path)

        return None

    def play(self):
        try:
            song = self.get_favorite_song()

            if song:
                pygame.mixer.music.load(song)
                pygame.mixer.music.play()
            else:
                print("No valid music selected.")

        except (pygame.error, OSError):
            print("Unable to play this music.")

    def stop(self):
        pygame.mixer.music.stop()

    def save_settings(self):
        try:
            data = {"favorite_song": self.__favorite_song}

            self.__settings_file.parent.mkdir(exist_ok=True)

            with open(self.__settings_file, "w") as file:
                json.dump(data, file, indent=4)

        except OSError:
            print("Unable to save music settings.")

    def load_settings(self):
        try:
            if self.__settings_file.exists():
                with open(self.__settings_file, "r") as file:
                    data = json.load(file)
                    self.__favorite_song = data.get("favorite_song")

        except (json.JSONDecodeError, OSError):
            self.__favorite_song = None