"""A cat head drawn with simple Tkinter shapes (ovals, polygons, lines, arcs).

CatHead is a child of BaseCat: BaseCat runs the timer loop and CatHead
only has to say how each state looks.
"""
import math
import tkinter as tk

from cat_base import BaseCat, STATES

# Colors
FUR = "#f0a35e"
ANGRY_FUR = "#f08060"
LIGHT_FUR = "#ffe6c7"
STRIPE = "#c97a35"
INNER_EAR = "#f7b6c2"
OUTLINE = "#6b3f1d"
BLACK = "#2b2b2b"
WHITE = "#ffffff"
EYE_COLOR = "#9bd04a"
NOSE = "#e8798f"
BLUSH = "#ff9aa8"
RED = "#e5483d"
PAGE = "#fff4d9"
BOOK_EDGE = "#655491"
YARN = "#e8587a"
YARN_DARK = "#a8304f"
SLEEP_BLUE = "#4466aa"


COATS = {
    "Ginger": (FUR, ANGRY_FUR, LIGHT_FUR, STRIPE),
    "Cream": ("#e7cfaa", "#ddb188", "#ffeed6", "#bd996d"),
    "Gray": ("#a2a8b6", "#92909e", "#e9e8ed", "#737a8a"),
}


class CatHead(BaseCat):
    """Draws the cat head and animates it."""

    def __init__(self, root, canvas, delay=80):
        super().__init__(root, canvas, delay)
        # dx and dy move the whole head (bouncing, shaking, breathing)
        self.dx = 0
        self.dy = 0
        self.set_coat("Ginger")

    def set_coat(self, coat):
        self.fur, self.angry_fur, self.light_fur, self.stripe = COATS.get(coat, COATS["Ginger"])

    # ---------- small drawing helpers ----------
    # Each helper adds self.dx / self.dy, so the whole head moves together.
    def oval(self, x1, y1, x2, y2, fill, outline=OUTLINE, width=2, tags="cat"):
        self.canvas.create_oval(x1 + self.dx, y1 + self.dy,
                                x2 + self.dx, y2 + self.dy,
                                fill=fill, outline=outline, width=width, tags=tags)

    def polygon(self, points, fill, outline=OUTLINE, width=2):
        """points is a flat list: [x1, y1, x2, y2, ...]"""
        moved = []
        for i in range(0, len(points), 2):
            moved.append(points[i] + self.dx)
            moved.append(points[i + 1] + self.dy)
        self.canvas.create_polygon(moved, fill=fill, outline=outline,
                                   width=width, tags="cat")

    def line(self, points, width=2, color=BLACK, tags="cat"):
        moved = []
        for i in range(0, len(points), 2):
            moved.append(points[i] + self.dx)
            moved.append(points[i + 1] + self.dy)
        self.canvas.create_line(moved, fill=color, width=width,
                                capstyle="round", tags=tags)

    def arc(self, x1, y1, x2, y2, start, extent, width=3, color=BLACK):
        """A curved line (a piece of an oval)."""
        self.canvas.create_arc(x1 + self.dx, y1 + self.dy,
                               x2 + self.dx, y2 + self.dy,
                               start=start, extent=extent, style="arc",
                               outline=color, width=width, tags="cat")

    # ---------- drawing the whole cat ----------
    def draw(self):
        self.canvas.delete("cat")
        self.move_head()

        # things behind the head
        if self.state == "happy":
            self.draw_sparkles()
        if self.state == "angry":
            self.draw_steam()

        # the head
        self.draw_ears()
        self.draw_head()
        self.draw_eyes()
        if self.state == "study":
            self.draw_glasses()
        self.draw_nose_and_mouth()
        self.draw_whiskers()

        # things in front of the head
        if self.state == "milk":
            self.draw_drinking()
        if self.state == "study":
            self.draw_book()
        if self.state == "sleep":
            self.draw_zzz()
        if self.state == "play":
            self.draw_yarn()
        if self.state == "angry":
            self.draw_anger_mark()

        self.draw_celebration(200, 200)

    def ball_x(self):
        """Where the ball of yarn is (it rolls from side to side)."""
        return 100 + 55 * math.sin(self.frame / 6)

    def move_head(self):
        """Decide how far the whole head is moved in this frame."""
        self.dx = 0
        self.dy = 0
        if self.state == "idle":
            self.dy = 2 * math.sin(self.frame / 8)         # slow breathing
        elif self.state in ("sad", "calm"):
            self.dy = 5 + 2 * math.sin(self.frame / 12)
        elif self.state == "study":
            self.dy = math.sin(self.frame / 10)            # tiny movement
        elif self.state == "sleep":
            self.dy = 6 + 3 * math.sin(self.frame / 10)    # head sinks down
        elif self.state == "milk":
            self.dy = 9 + 6 * abs(math.sin(self.frame / 4))
        elif self.state == "play":
            self.dx = (self.ball_x() - 100) / 8            # follows the ball
        elif self.state == "angry":
            if self.frame % 2 == 0:                        # shaking
                self.dx = 3
            else:
                self.dx = -3
        elif self.state == "happy":
            self.dy = -abs(8 * math.sin(self.frame / 3))   # bouncing

    def is_blinking(self):
        return self.frame % 40 >= 38

    # ---------- parts of the head ----------
    def draw_ears(self):
        for side in (-1, 1):            # -1 = left ear, 1 = right ear
            tip_x = 0                   # moves the ear tip outwards
            tip_y = 0                   # moves the ear tip down
            if self.state == "sleep":
                tip_x = 4
                tip_y = 8
            elif self.state == "sad":
                tip_x, tip_y = 9, 13
            elif self.state == "angry":
                tip_x = 16              # ears go flat
                tip_y = 18
            elif self.state == "happy" or self.state == "play":
                tip_y = -4
            elif self.state == "idle" and side == 1 and self.frame % 50 < 4:
                tip_y = 6               # the right ear twitches

            self.polygon([100 + side * 62, 78,
                          100 + side * (56 + tip_x), 22 + tip_y,
                          100 + side * 12, 52], self.fur)
            self.polygon([100 + side * 50, 70,
                          100 + side * (48 + tip_x // 2), 35 + tip_y // 2,
                          100 + side * 22, 56], INNER_EAR, "")

    def draw_head(self):
        fur = self.fur
        if self.state == "angry":
            fur = self.angry_fur
        self.oval(28, 48, 172, 168, fur)
        # forehead stripes
        self.line([100, 50, 100, 66], 3, self.stripe)
        self.line([88, 52, 90, 64], 3, self.stripe)
        self.line([112, 52, 110, 64], 3, self.stripe)
        # light muzzle and cheeks
        self.oval(68, 106, 132, 152, self.light_fur, "")
        cheek = BLUSH
        if self.state == "angry":
            cheek = RED
        self.oval(40, 112, 66, 130, cheek, "")
        self.oval(134, 112, 160, 130, cheek, "")

    def draw_eyes(self):
        for side in (-1, 1):
            x = 100 + side * 30
            y = 98
            if self.state in ("sleep", "calm", "milk"):
                # closed, relaxed eyes
                self.arc(x - 11, y - 6, x + 11, y + 8, 180, 180)
            elif self.state == "happy":
                # happy ^ ^ eyes
                self.arc(x - 11, y - 6, x + 11, y + 8, 0, 180)
            elif self.is_blinking():
                self.line([x - 11, y, x + 11, y], 3)
            else:
                self.draw_open_eye(x, y, side)

            if self.state == "sad":
                self.line([x - side * 10, y - 19, x + side * 9, y - 14], 2)

    def draw_open_eye(self, x, y, side):
        look_x = 0
        look_y = 0
        if self.state == "idle":
            # look around slowly: middle, right, middle, left
            look_x = (0, 3, 0, -3)[(self.frame // 20) % 4]
        elif self.state == "study":
            # read a line from left to right, then jump back to the start
            look_x = -4 + (self.frame // 2 % 5) * 2
            look_y = 2
        elif self.state == "play":
            # watch the ball (the head already follows it a little)
            look_x = (self.ball_x() - 100) / 14
            look_y = 2

        self.oval(x - 12, y - 14, x + 12, y + 14, EYE_COLOR)       # eye
        self.oval(x - 3 + look_x, y - 10 + look_y,
                  x + 3 + look_x, y + 10 + look_y, BLACK, "")      # pupil
        self.oval(x - 8, y - 10, x - 3, y - 5, WHITE, "")          # shine

        if self.state == "angry":
            # a lid that slopes down towards the nose makes the cat look mad
            outer = x + side * 14
            inner = x - side * 14
            self.polygon([outer, y - 16, inner, y - 16,
                          inner, y + 2, outer, y - 10], self.angry_fur, "")
            self.line([outer, y - 10, inner, y + 2], 3, BLACK)

    def draw_glasses(self):
        """Draw both lenses and their connecting frame in the same pose."""
        left, right, eye_y, radius = 70, 130, 98, 17
        self.line([left + radius, eye_y, 100, eye_y - 3, right - radius, eye_y],
                  3, BLACK, ("cat", "glasses_bridge"))
        self.line([left - radius, eye_y, 36, eye_y - 6], 3, BLACK,
                  ("cat", "glasses_arm"))
        self.line([right + radius, eye_y, 164, eye_y - 6], 3, BLACK,
                  ("cat", "glasses_arm"))
        for center in (left, right):
            self.oval(center - radius, eye_y - radius, center + radius, eye_y + radius,
                      "", BLACK, 3, ("cat", "glasses_lens"))

    def draw_nose_and_mouth(self):
        # nose
        self.polygon([93, 112, 107, 112, 100, 121], NOSE)
        self.line([100, 121, 100, 127], 2, OUTLINE)

        if self.state == "happy":
            # big open smile with a tongue
            self.canvas.create_arc(82 + self.dx, 114 + self.dy,
                                   118 + self.dx, 142 + self.dy,
                                   start=180, extent=180, style="chord",
                                   fill="#c0392b", outline=OUTLINE, width=2,
                                   tags="cat")
            self.oval(93, 130, 107, 140, NOSE, "")
        elif self.state in ("angry", "sad"):
            # a frown
            self.arc(86, 128, 114, 146, 0, 180, 3, OUTLINE)
        elif self.state == "sleep" and self.frame % 20 < 8:
            # a small round mouth while breathing out
            self.oval(96, 127, 104, 135, BLACK, "")
        else:
            # the usual cat mouth: two little curves
            self.arc(86, 122, 100, 134, 180, 180, 2, OUTLINE)
            self.arc(100, 122, 114, 134, 180, 180, 2, OUTLINE)

    def draw_whiskers(self):
        for side in (-1, 1):
            for k in (-1, 0, 1):
                self.line([100 + side * 28, 126 + k * 4,
                           100 + side * 84, 124 + k * 10], 2, OUTLINE)

    # ---------- extras for each state ----------
    def draw_drinking(self):
        """Lucy lowers her head and laps at the milk."""
        self.draw_milk_bowl(100, 169)
        if self.frame % 8 < 4:
            self.oval(96, 146 - self.dy, 104, 173 - self.dy, "#ee8da2", OUTLINE, 1)

    def draw_book(self):
        """An open book with moving text lines and a turning page."""
        # two pages
        self.polygon([30, 146, 100, 154, 100, 194, 30, 186], PAGE, BOOK_EDGE, 3)
        self.polygon([170, 146, 100, 154, 100, 194, 170, 186], PAGE, BOOK_EDGE, 3)
        # text lines
        for offset in (0, 9, 18, 27):
            self.line([40, 157 + offset, 90, 162 + offset], 1, "#a38f75")
            self.line([110, 162 + offset, 160, 157 + offset], 1, "#a38f75")
        # every 30 frames a page is turned (the last 6 frames)
        step = self.frame % 30
        if step >= 24:
            x = 170 - (step - 24) * 28
            self.polygon([100, 154, x, 148, x, 188, 100, 194], WHITE, "#a38f75", 2)
        # paws holding the book
        self.oval(20, 166, 46, 192, self.fur)
        self.oval(154, 166, 180, 192, self.fur)

    def draw_zzz(self):
        """Three Z letters (drawn with lines) float up and away."""
        for k in range(3):
            t = (self.frame + k * 10) % 30
            x = 136 + t * 1.0 + k * 6
            y = 80 - t * 1.6
            size = 6 + k * 3
            self.line([x, y, x + size, y, x, y + size, x + size, y + size],
                      3, SLEEP_BLUE)

    def draw_yarn(self):
        """A ball of yarn rolls in front of the cat."""
        x = self.ball_x()
        y = 176 - abs(5 * math.sin(self.frame / 2))     # little hops
        r = 17
        if math.cos(self.frame / 6) > 0:                # which way it rolls
            way = 1
        else:
            way = -1
        # the loose thread trails behind the ball
        self.line([x - way * 14, y + 8, x - way * 26, y + 14,
                   x - way * 34, y + 8, x - way * 44, y + 12], 2, YARN_DARK)
        self.oval(x - r, y - r, x + r, y + r, YARN, YARN_DARK)
        # curved lines turn around the ball, so it looks like it rolls
        for k in range(3):
            start = (k * 60 + self.frame * 25 * way) % 360
            self.arc(x - r + 4, y - r + 4, x + r - 4, y + r - 4,
                     start, 90, 2, YARN_DARK)
        # an arm reaches from the chin to the ball and taps it
        reach = 8 * abs(math.sin(self.frame / 3))
        paw_x = x - way * 4
        paw_y = y - r + 2 + reach
        self.line([100 + (x - 100) * 0.3, 160, paw_x, paw_y], 14, self.fur)
        self.oval(paw_x - 9, paw_y - 8, paw_x + 9, paw_y + 8, self.fur)

    def draw_steam(self):
        """White puffs come out of the ears."""
        for side in (-1, 1):
            for k in (0, 1):
                t = (self.frame + k * 9) % 18
                x = 100 + side * (74 + t * 0.8)
                y = 34 - t * 1.4
                size = 3 + t // 4
                self.oval(x - size, y - size, x + size, y + size,
                          WHITE, "#cccccc", 1)

    def draw_anger_mark(self):
        """A red ! above the head that gets bigger and smaller."""
        h = 1.0
        if self.frame % 4 < 2:
            h = 1.3
        self.polygon([96, 26 - 12 * h, 104, 26 - 12 * h,
                      102, 26 + 4 * h, 98, 26 + 4 * h], RED, "")
        self.oval(96, 26 + 8 * h, 104, 26 + 16 * h, RED, "")

    def draw_sparkles(self):
        """Little stars twinkle around the happy cat."""
        spots = ((14, 50), (186, 56), (12, 120), (188, 126),
                 (62, 16), (140, 14))
        for k in range(len(spots)):
            x, y = spots[k]
            s = 2 + abs((self.frame + k * 4) % 12 - 6)    # grows and shrinks
            self.polygon([x, y - s, x + s / 3, y - s / 3,
                          x + s, y, x + s / 3, y + s / 3,
                          x, y + s, x - s / 3, y + s / 3,
                          x - s, y, x - s / 3, y - s / 3], "#ffd54a", "#e0a800", 1)


# ---------- standalone test ----------
if __name__ == "__main__":
    root = tk.Tk()
    root.title("Cat head | Animation test")
    canvas = tk.Canvas(root, width=200, height=200, bg="#e9f5e1",
                       highlightthickness=0)
    canvas.pack()

    cat = CatHead(root, canvas)
    cat.start()

    chosen = tk.StringVar(root, value=cat.state)
    group = tk.LabelFrame(root, text="State", padx=6, pady=4)
    group.pack(padx=8, pady=4, fill="x")
    for name in STATES:
        button = tk.Radiobutton(
            group, text=name.title(), value=name, variable=chosen,
            indicatoron=False,
            command=lambda value=name: cat.set_state(value),
        )
        button.pack(side="left")

    root.mainloop()
