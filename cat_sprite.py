"""A cat made of our own PNG drawings.

Put the pictures in the "art" folder and name them like this:

    idle_1.png   idle_2.png   idle_3.png ...
    study_1.png  study_2.png ...
    sleep_1.png  ...
    play_1.png   ...
    angry_1.png  ...
    happy_1.png  ...
    milk_1.png   ... (optional)

Every state needs at least one picture. The pictures of a state are shown
one after another, again and again. All pictures should have the same size
and a transparent background.
"""
import os
import tkinter as tk

from cat_base import BaseCat, STATES

# How long one picture stays on screen (milliseconds). Change these numbers
# if an animation feels too fast or too slow.
FRAME_TIME = {
    "idle": 400,
    "study": 400,
    "sleep": 600,
    "play": 150,
    "angry": 100,
    "happy": 150,
    "sad": 550,
    "calm": 650,
    "milk": 160,
}


class SpriteCat(BaseCat):
    """Shows PNG pictures instead of drawing shapes."""

    def __init__(self, root, canvas, art_folder="art"):
        super().__init__(root, canvas, delay=FRAME_TIME["idle"])
        self.pictures = {}      # state name -> list of pictures
        self.load_pictures(art_folder)

    def load_pictures(self, art_folder):
        """Load idle_1.png, idle_2.png ... until a number is missing."""
        for state in STATES:
            frames = []
            number = 1
            while True:
                path = os.path.join(art_folder, "%s_%d.png" % (state, number))
                if not os.path.exists(path):
                    break
                # we keep the pictures in a list, otherwise Tkinter forgets them
                frames.append(tk.PhotoImage(file=path))
                number += 1
            self.pictures[state] = frames

    def has_art(self):
        """True when at least the idle pictures exist."""
        return len(self.pictures["idle"]) > 0

    def get_size(self):
        """Width and height of the pictures."""
        first = self.pictures["idle"][0]
        return first.width(), first.height()

    def set_state(self, state):
        if state in STATES and state != self.state:
            self.delay = FRAME_TIME[state]
        super().set_state(state)

    def draw(self):
        self.canvas.delete("cat")
        frames = self.pictures[self.state]
        if len(frames) == 0:
            fallback = "sleep" if self.state == "calm" else "idle"
            frames = self.pictures[fallback] or self.pictures["idle"]
        if len(frames) == 0:
            return
        picture = frames[self.frame % len(frames)]
        self.canvas.create_image(0, 0, image=picture, anchor="nw", tags="cat")
        if self.state == "milk" and not self.pictures["milk"]:
            scale = min(picture.width(), picture.height()) / 200
            self.draw_milk_bowl(picture.width() / 2,
                                picture.height() - 25 * scale, scale)
        self.draw_celebration(picture.width(), picture.height())
