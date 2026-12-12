"""The "How are you feeling?" part of the window (the CatPal feature).

Our teammate wrote two classes in the "catpal" folder:
  MoodManager - remembers the mood and gives the cat's answer
  MusicPlayer - plays an MP3 file and remembers the favorite song

We did NOT change those files. This panel only CALLS their methods from
buttons. In the teammate's console program the same methods were called
after input() and their answers were shown with print().
"""
import os
os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"      # hide pygame's hello text

import tkinter as tk
from tkinter import filedialog, ttk

import pygame

from app_paths import resource
from catpal.mood_manager import MoodManager
from catpal.music_player import MusicPlayer
from ui_theme import CREAM, FONT, INK, LILAC, MUTED, PAPER, Card, configure_style

MOODS = ("happy", "sad", "stressed", "tired", "angry")

# (name in the list, file). The files are inside the "catpal" folder.
# MusicPlayer looks up a relative path like this one in that folder.
SONGS = (
    ("Calm Piano", "assets/music/calm_piano.mp3"),
    ("Lo-fi Study", "assets/music/lofi_study.mp3"),
    ("Happy Acoustic", "assets/music/happy_acoustic.mp3"),
    ("Relaxing Ambient", "assets/music/relaxing_ambient.mp3"),
    ("Favorite", "assets/music/favorite.mp3"),
)


class DashboardMusicPlayer(MusicPlayer):
    """Let the dashboard own persistence through AppSettings."""

    def save_settings(self):
        pass


class MoodPanel(tk.Frame):
    """Mood buttons, the cat's answer and a small music player."""

    def __init__(self, parent, settings, on_mood=None, on_milk=None):
        super().__init__(parent, bg=CREAM)
        root = self.winfo_toplevel()
        if not hasattr(root, "study_styles_configured"):
            root.option_add("*Font", (FONT, 10))
            configure_style(root)
        self.columnconfigure((0, 1), weight=1, uniform="cards")
        self.rowconfigure(0, weight=1)
        self.settings = settings
        self.shown_mood = None
        self.on_mood = on_mood              # the App is told when the mood changes
        self.mood_manager = MoodManager()   # the teammate's class
        self.player = self.make_player()    # the teammate's class (or None)
        self.meow = self.load_meow() if self.player is not None else None
        self.meow_channel = None
        self.choices = list(SONGS)          # grows when we pick our own music

        self.build_moods(on_milk)
        self.build_music()
        self.select_favorite()
        self.current_title = None
        self.playing_index = None
        self.poll_job = self.after(500, self.poll_playback)

    def make_player(self):
        """MusicPlayer needs a sound device. Without one we run without music."""
        try:
            return DashboardMusicPlayer()
        except pygame.error:
            return None

    def load_meow(self):
        try:
            return pygame.mixer.Sound(resource("catpal", "assets", "sounds", "meow.ogg"))
        except (OSError, pygame.error):
            return None

    def play_meow(self):
        if self.meow is None or self.settings.get("mute_effects"):
            return
        if self.meow_channel is not None and self.meow_channel.get_busy():
            if self.meow_channel.get_sound() == self.meow:
                return
        self.meow.set_volume(self.meow_volume.get() / 100)
        self.meow_channel = self.meow.play()

    def stop_meow(self):
        if self.meow_channel is not None and self.meow_channel.get_sound() == self.meow:
            self.meow_channel.stop()

    # ---------- building the widgets ----------
    def add_card(self, column, title):
        card = Card(self, padding=20)
        card.grid(row=0, column=column, sticky="nsew",
                  padx=(0, 7) if column == 0 else (7, 0))
        tk.Label(card.body, text=title, bg=PAPER, fg=INK,
                 font=(FONT, 17, "bold")).pack(anchor="w", pady=(0, 14))
        return card.body

    def build_moods(self, on_milk):
        card = self.add_card(0, "How are you feeling?")
        row = tk.Frame(card, bg=PAPER)
        row.pack(fill="x")
        row.columnconfigure((0, 1), weight=1)
        self.selected_mood = tk.StringVar(self)
        self.mood_buttons = {}
        for index, mood in enumerate(MOODS):
            button = ttk.Radiobutton(row, text=mood.title(), style="Mood.TRadiobutton",
                                     variable=self.selected_mood, value=mood,
                                     command=lambda value=mood: self.choose_mood(value))
            button.grid(row=index // 2, column=index % 2, sticky="ew", padx=(0, 4), pady=2)
            self.mood_buttons[mood] = button

        if on_milk is not None:
            milk_row, milk_column = divmod(len(MOODS), 2)
            self.milk_button = ttk.Radiobutton(
                row, text="Drink milk", style="Mood.TRadiobutton",
                variable=self.selected_mood, value="milk", command=on_milk)
            self.milk_button.grid(row=milk_row, column=milk_column, sticky="ew",
                                  padx=(0, 4), pady=2)

        self.reply = tk.Label(card, text=self.mood_manager.get_response(),
                              bg=LILAC, fg="#513f5e", anchor="w",
                              font=(FONT, 11), wraplength=215, justify="left",
                              padx=12, pady=10)
        self.reply.pack(fill="x", pady=(12, 6))
        self.hint = tk.Label(card, text="", bg=PAPER, fg=MUTED,
                             wraplength=215, justify="left")
        self.hint.pack(anchor="w")

    def build_music(self):
        card = self.add_card(1, "Music")
        self.song_box = ttk.Combobox(card, state="readonly", width=19)
        self.song_box.pack(fill="x")
        self.refresh_song_list()

        row = tk.Frame(card, bg=PAPER)
        row.pack(fill="x", pady=(10, 6))
        self.play_button = ttk.Button(row, text="Play music", style="Primary.TButton",
                                      command=self.toggle_music)
        self.play_button.pack(side="left")
        ttk.Button(row, text="Stop", style="Quiet.TButton", command=self.stop_music).pack(side="left", padx=6)
        ttk.Button(card, text="Choose a file", style="Quiet.TButton", command=self.choose_own).pack(anchor="w")

        self.volume = self.add_volume(card, "Music volume", "volume", self.change_volume)
        self.meow_volume = self.add_volume(card, "Meow volume", "meow_volume", self.change_meow_volume)
        self.status = tk.Label(card, text="", bg=PAPER, fg=MUTED, wraplength=215,
                               justify="left")
        self.status.pack(anchor="w")
        if self.player is None:
            self.status.config(text="No sound device found, so there is no music.")

    def add_volume(self, card, label, key, change):
        row = tk.Frame(card, bg=PAPER)
        row.pack(fill="x", pady=(9, 3))
        tk.Label(row, text=label, width=13, anchor="w", bg=PAPER, fg=MUTED).pack(side="left")
        try:
            volume = min(100, max(0, int(self.settings.get(key))))
        except (ValueError, TypeError, OverflowError):
            volume = 70
        value = tk.IntVar(self, value=volume)
        scale = ttk.Scale(row, from_=0, to=100, variable=value, command=change)
        scale.pack(side="left", fill="x", expand=True)
        scale.bind("<ButtonRelease-1>", lambda event: self.settings.set(key, value.get()))
        scale.bind("<KeyRelease>", lambda event: self.settings.set(key, value.get()))
        change(volume)
        return value

    def refresh_song_list(self):
        titles = []
        for title, path in self.choices:
            titles.append(title)
        self.song_box["values"] = titles

    def select_favorite(self):
        """Select the song we played last time (or the first one)."""
        saved = self.settings.get("favorite_song")
        if saved:
            for i in range(len(self.choices)):
                if self.choices[i][1] == saved:
                    self.song_box.current(i)
                    return
            if isinstance(saved, str) and os.path.isabs(saved) and os.path.isfile(saved):
                self.add_own_song(saved)       # our own file from last time
                return
        self.song_box.current(0)

    # ---------- what the buttons do ----------
    def choose_mood(self, mood):
        if mood not in MOODS:
            self.reply.config(text="Meow! Please choose a valid mood.")
            return
        if self.on_mood is not None:
            self.on_mood(mood)
        else:
            self.show_mood(None if self.shown_mood == mood else mood)

    def show_mood(self, mood):
        if self.selected_mood.get() != (mood or ""):
            self.selected_mood.set(mood or "")
        if mood == self.shown_mood:
            return
        self.shown_mood = mood
        if mood == "milk":
            self.reply.config(text="Lucy is drinking milk.")
            self.hint.config(text="")
            return
        if mood is None:
            self.mood_manager = MoodManager()
        else:
            self.mood_manager.set_mood(mood)
        self.reply.config(text=self.mood_manager.get_response())
        hint = "Music can help. Choose a song and press Play music."
        self.hint.config(text=hint if self.mood_manager.suggest_music() else "")

    def toggle_music(self):
        if (self.current_title is not None and pygame.mixer.music.get_busy()
                and self.song_box.current() == self.playing_index):
            self.stop_music()
        else:
            self.play()

    def play(self):
        if self.player is None:
            return
        index = self.song_box.current()
        if index < 0:
            return
        title, path = self.choices[index]
        self.player.stop()
        self.current_title = None
        self.playing_index = None
        self.play_button.config(text="Play music")

        self.player.set_favorite_song(path)     # the player remembers it
        self.player.play()

        # play() only prints a message when something is wrong, so we ask
        # pygame if the music really started
        if pygame.mixer.music.get_busy():
            self.current_title = title
            self.playing_index = index
            self.play_button.config(text="Stop music")
            self.settings.set("favorite_song", path)
            self.status.config(text="Playing: " + title, fg="#344d41")
        else:
            self.status.config(text="Meow... I cannot play this file.", fg="#983d2a")

    def change_volume(self, value):
        if self.player is not None:
            pygame.mixer.music.set_volume(float(value) / 100)

    def change_meow_volume(self, value):
        if self.meow is not None:
            self.meow.set_volume(float(value) / 100)

    def save_volume(self, event=None):
        self.settings.set("volume", self.volume.get())

    def poll_playback(self):
        if self.current_title is not None and not pygame.mixer.music.get_busy():
            self.status.config(text="Finished: " + self.current_title, fg="#453529")
            self.current_title = None
            self.playing_index = None
            self.play_button.config(text="Play music")
        self.poll_job = self.after(500, self.poll_playback)

    def shutdown(self):
        self.after_cancel(self.poll_job)
        self.stop_music()
        self.stop_meow()

    def stop_music(self):
        if self.player is not None:
            self.player.stop()
            self.current_title = None
            self.playing_index = None
            self.play_button.config(text="Play music")
            self.status.config(text="Stopped.", fg=MUTED)

    def choose_own(self):
        path = filedialog.askopenfilename(
            parent=self,
            title="Choose your favorite music",
            filetypes=[("Music files", "*.mp3 *.wav *.ogg")],
        )
        if path:
            self.add_own_song(os.path.normpath(path))

    def add_own_song(self, path):
        """Put one of our own files in the list and select it."""
        title = "My music: " + os.path.basename(path)
        if (title, path) not in self.choices:
            self.choices.append((title, path))
        self.refresh_song_list()
        self.song_box.current(self.choices.index((title, path)))
