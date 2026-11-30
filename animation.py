"""Draw and animate the PandaPal cat using Tkinter Canvas shapes."""
import math
import random
import tkinter as tk

STATES = ("idle", "walk", "dance", "eat", "sleep", "drink", "study")
MOODS = ("happy", "normal", "sad", "angry")

FUR = "#a58aa5"
DARK_FUR = "#775d79"
INNER_EAR = "#e0aec7"
BLACK = "#49374c"
WHITE = "#ffffff"
OUTLINE = "#5f4861"


class Animation:
    """Render the cat and report walk steps to the caller."""

    def __init__(self, root, canvas, delay=120, on_move=None, walk_speed=3):
        self.root = root
        self.canvas = canvas
        self.delay = delay
        self.on_move = on_move
        self.walk_speed = walk_speed
        self.direction = 1
        self.state = "idle"
        self.mood = "normal"
        self.frame = 0
        self._displayed_frame = 0
        self.running = False
        self._job = None

    # ---------- control ----------
    def set_state(self, state):
        if state in STATES and state != self.state:
            self.state = state
            self.frame = 1
            self._displayed_frame = 0
            # Replace the previous pose immediately, without taking a step.
            self.draw(0)

    def set_mood(self, mood):
        if mood in MOODS and mood != self.mood:
            self.mood = mood
            self.draw(self._displayed_frame)

    def reverse(self):
        self.direction *= -1

    def start(self):
        if not self.running:
            self.running = True
            self._tick()

    def stop(self):
        self.running = False
        if self._job is not None:
            self.root.after_cancel(self._job)
            self._job = None

    def _tick(self):
        if not self.running:
            return
        # Keep one pending timer, even if on_move stops or restarts us.
        self._job = self.root.after(self.delay, self._tick)
        self._displayed_frame = self.frame
        self.draw(self._displayed_frame)
        self.frame += 1
        if self.state == "walk":
            if random.random() < 0.02:
                self.reverse()
            if self.on_move is not None:
                self.on_move(self.direction * self.walk_speed)

    # ---------- drawing ----------
    def _oval(self, x1, y1, x2, y2, fill=FUR, outline=OUTLINE, width=2):
        self.canvas.create_oval(x1, y1, x2, y2, fill=fill, outline=outline,
                                width=width, tags="panda")

    def draw(self, frame):
        c = self.canvas
        c.delete("panda")
        s, m = self.state, self.mood
        # Sample a complete stride instead of jumping between two poses.
        beat = math.sin(math.tau * (frame % 12) / 12)

        dy = 0
        breath = 0
        if s == "walk":
            dy = -2 * beat ** 2
        elif s == "dance":
            dy = -5 * beat ** 2
        elif s == "sleep":
            # One gentle breath takes 32 frames.
            breath = 2 * (1 - math.cos(math.tau * (frame % 32) / 32))
            dy = -breath / 2

        if s == "dance":
            self._confetti(frame)

        # The tail sits behind the body and sways when the cat is awake.
        if s == "sleep":
            c.create_line(158, 144, 182, 143, 187, 127, 176, 122,
                          smooth=True, capstyle="round", width=11,
                          fill=DARK_FUR, tags="panda")
        else:
            sway = 5 * math.sin(frame * math.tau / 16)
            c.create_line(135, 163 + dy, 166, 164 + dy, 181, 146 + dy,
                          179 + sway, 127 + dy, smooth=True,
                          capstyle="round", width=11, fill=DARK_FUR,
                          tags="panda")

        if s == "sleep":
            # Stretch the body sideways and tuck the paws behind the head.
            self._oval(144, 137, 184, 160, DARK_FUR)
            self._oval(128, 147, 172, 169, DARK_FUR)
            self._oval(89, 113 - breath, 179, 160)
            self._oval(121, 140, 153, 161, DARK_FUR)
        else:
            left_step = -5 * max(0, beat) if s == "walk" else 0
            right_step = -5 * max(0, -beat) if s == "walk" else 0
            self._oval(58, 164 + dy + left_step,
                       95, 193 + dy + left_step, DARK_FUR)
            self._oval(105, 164 + dy + right_step,
                       142, 193 + dy + right_step, DARK_FUR)
            self._oval(58, 118 + dy, 142, 185 + dy)

        # Raise the bamboo, chew, then lower it to show the mood again.
        bite = frame % 12
        bamboo_lift = (0, 3, 6, 9, 12, 12, 12, 12, 9, 6, 3, 1)[bite]
        chewing = bite in (4, 6)
        if s == "eat" and chewing:
            bamboo_lift -= 2  # The paws dip slightly with each bite.

        # --- arms ---
        if s == "dance":
            # Each paw travels through the middle before changing sides.
            for x, swing in ((36, beat), (131, -beat)):
                top = 109 + dy - 21 * swing
                self._oval(x, top, x + 33, top + 45, DARK_FUR)
        elif s == "idle" and m == "happy":
            # Follow the crossed-paw pose in the star-glasses reference.
            self._curved_shape(
                ((137, 125), (117, 125), (101, 134), (79, 141),
                 (71, 148), (82, 156), (106, 151), (138, 145), (143, 135)),
                dy, FUR, OUTLINE,
            )
            self._curved_shape(
                ((63, 124), (83, 128), (101, 137), (124, 145), (133, 152),
                 (125, 159), (104, 157), (80, 151), (61, 145), (56, 135)),
                dy, FUR, OUTLINE,
            )
        elif s == "eat":
            self._oval(60, 122 - bamboo_lift, 86, 160, DARK_FUR)
            self._oval(114, 122 - bamboo_lift, 140, 160, DARK_FUR)
        elif s != "sleep":
            self._oval(42, 128 + dy, 70, 172 + dy, DARK_FUR)
            if s != "drink":
                self._oval(130, 128 + dy, 158, 172 + dy, DARK_FUR)

        # Rest the lowered head against a pillow in front of the body.
        if s == "sleep":
            self._oval(22, 138, 135, 166, "#e6dbff", "#9d80cb")
            self._oval(29, 143, 128, 161, "#f4edff", "#c5afe8", 1)
            dy += 18

        # Move only the head to the left so it rests on the pillow.
        before_head = c.find_withtag("panda") if s == "sleep" else ()

        # Trace the reference's tall left ear, folded right ear, and cheeks.
        silhouette = (
            (44, 91), (46, 75), (56, 57), (70, 38), (89, 27),
            (96, 29), (94, 43), (90, 48), (103, 46), (116, 50),
            (132, 46), (150, 46), (157, 51), (153, 59), (146, 67),
            (154, 83), (158, 99), (153, 113), (141, 122),
            (125, 128), (96, 130), (71, 127), (54, 120), (45, 109),
        )
        self._curved_shape(silhouette, dy, FUR, OUTLINE)
        self._curved_shape(((54, 68), (62, 51), (78, 36), (89, 33),
                          (87, 44), (78, 53), (69, 54)),
                         dy, INNER_EAR, OUTLINE)
        self._curved_shape(((126, 53), (142, 50), (151, 52), (148, 58),
                          (143, 63), (137, 56)),
                         dy, INNER_EAR, OUTLINE)
        for x in (63, 137):
            self._oval(x - 7, 104 + dy, x + 7, 111 + dy,
                       INNER_EAR, "", 0)
        for side in (-1, 1):
            c.create_line(100 + side * 34, 105 + dy,
                          100 + side * 56, 101 + dy, fill=OUTLINE,
                          width=1, tags="panda")
            c.create_line(100 + side * 34, 109 + dy,
                          100 + side * 55, 114 + dy, fill=OUTLINE,
                          width=1, tags="panda")

        if s in ("dance", "drink"):
            self._headphones(dy, frame)
        if m == "happy" and s not in ("dance", "drink", "sleep"):
            self._star_glasses(dy)
        else:
            self._eyes(dy, m, s)
        # nose
        c.create_polygon(94, 101 + dy, 106, 101 + dy, 100, 108 + dy,
                         fill=BLACK, tags="panda")
        if s == "sleep":
            for x in (67, 133):
                self._oval(x - 7, 107 + dy, x + 7, 114 + dy, "#f4b8ca", "")
            if m == "normal" and frame % 16 < 7:
                self._oval(97, 112 + dy, 103, 120 + dy, BLACK, "")
            else:
                self._mouth(dy, m, False)
        else:
            self._mouth(dy, m, s == "eat" and chewing)

        if s == "sleep":
            for item in c.find_withtag("panda")[len(before_head):]:
                c.move(item, -22, 0)

        # --- extras ---
        if s == "eat":
            self._bamboo(bamboo_lift)
        if s == "drink":
            self._cup(frame)
        if s == "study":
            self._book(frame)
        if s == "sleep":
            # Two staggered snores float past the ear.
            for x, size, offset in ((157, 8, 0), (174, 12, 10)):
                y = 72 - (frame + offset) % 20 * 2
                c.create_line(x, y, x + size, y, x, y + size,
                              x + size, y + size,
                              fill="#4466aa", width=2, tags="panda")

    def _confetti(self, frame):
        """Draw falling party confetti behind the cat."""
        colors = ("#ed75a8", "#9678df", "#42a9ad", "#f3ae37")
        for index, x in enumerate((16, 29, 40, 59, 81, 110, 141, 163, 180)):
            y = 15 + (frame * 5 + index * 23) % 151
            color = colors[index % len(colors)]
            if index % 2:
                self._oval(x, y, x + 5, y + 5, color, "", 0)
            else:
                self.canvas.create_polygon(
                    x, y + 4, x + 4, y, x + 8, y + 4, x + 4, y + 8,
                    fill=color, tags="panda",
                )

    def _curved_shape(self, points, dy, fill, outline):
        coords = [coord for x, y in points for coord in (x, y + dy)]
        self.canvas.create_polygon(
            *coords, fill=fill, outline=outline, width=2, smooth=True,
            tags="panda",
        )

    def _star_glasses(self, dy):
        """Draw the star-shaped sunglasses from the happy reference."""
        c = self.canvas
        c.create_line(49, 87 + dy, 151, 87 + dy, fill=BLACK,
                      width=4, tags="panda")
        for x in (76, 124):
            points = []
            for index in range(10):
                radius = 20 if index % 2 == 0 else 11
                angle = index * math.pi / 5 - math.pi / 2
                points.extend((x + radius * math.cos(angle),
                               88 + dy + radius * math.sin(angle)))
            c.create_polygon(*points, fill="#815467", outline=BLACK,
                             width=2, tags="panda")
            c.create_line(x - 5, 82 + dy, x + 4, 95 + dy, fill="#f8dbe7",
                          width=3, capstyle="round", tags="panda")

    def _headphones(self, dy, frame):
        c = self.canvas
        c.create_arc(43, 33 + dy, 157, 121 + dy, start=0, extent=180,
                     style="arc", outline=BLACK, width=5, tags="panda")
        for x in (49, 151):
            self._oval(x - 8, 68 + dy, x + 8, 96 + dy, BLACK)
            self._oval(x - 4, 73 + dy, x + 4, 91 + dy, INNER_EAR, "", 0)
        for x, offset in ((28, 0), (171, 7)):
            y = 64 - (frame + offset) % 16 * 2
            self._oval(x - 5, y - 3, x + 2, y + 3, BLACK, "", 0)
            c.create_line(x + 2, y, x + 2, y - 15, x + 9, y - 10,
                          fill=BLACK, width=2, tags="panda")

    def _eyes(self, dy, mood, state):
        c = self.canvas
        for x in (77, 123):
            y = 92 + dy
            if state == "sleep" and mood != "normal":
                # Curved lids show mood while the eyes stay closed.
                start = 0 if mood == "happy" else 180
                c.create_arc(x - 6, y - 4, x + 6, y + 4,
                             start=start, extent=180, style="arc",
                             outline=BLACK, width=3, tags="panda")
            elif state == "sleep":
                c.create_line(x - 6, y, x + 6, y, fill=BLACK,
                              width=3, tags="panda")
            elif mood == "angry":
                tilt = 1 if x < 100 else -1
                c.create_polygon(x - 8, y - 4 - tilt * 3,
                                 x + 8, y - 4 + tilt * 3,
                                 x + 5, y + 4, x - 5, y + 4,
                                 fill=BLACK, tags="panda")
            elif state == "dance" and mood == "normal":
                c.create_line(x - 5, y, x + 5, y, fill=BLACK,
                              width=2, tags="panda")
            elif mood == "happy":
                c.create_arc(x - 6, y - 4, x + 6, y + 8, start=0, extent=180,
                             style="arc", outline=BLACK, width=3, tags="panda")
            else:
                # A dark eye with a small highlight gives a softer gaze.
                c.create_oval(x - 5, y - 4, x + 5, y + 4,
                              fill=BLACK, outline=BLACK,
                              tags="panda")
                c.create_oval(x - 2, y - 3, x + 1, y,
                              fill=WHITE, outline="", tags="panda")
                if mood == "sad":
                    tilt = 1 if x < 100 else -1
                    c.create_line(x - 5, y - 5 + tilt,
                                  x + 5, y - 5 - tilt,
                                  fill=BLACK, width=2, tags="panda")
        if mood == "sad":
            c.create_oval(70, 100 + dy, 76, 110 + dy, fill="#5aa9ff",
                          outline="", tags="panda")

    def _mouth(self, dy, mood, chewing):
        c = self.canvas
        # Show the mood between bites and throughout sleep.
        if chewing:
            self._oval(92, 112 + dy, 108, 124 + dy, "#d9534f", BLACK, 2)
        elif mood == "normal":
            c.create_line(92, 116 + dy, 108, 116 + dy, width=3, fill=BLACK,
                          tags="panda")
        elif mood == "happy":
            c.create_arc(88, 104 + dy, 112, 126 + dy, start=180, extent=180,
                         style="arc", width=3, outline=BLACK, tags="panda")
        else:  # sad or angry
            c.create_arc(90, 116 + dy, 110, 130 + dy, start=0, extent=180,
                         style="arc", width=3, outline=BLACK, tags="panda")

    def _cup(self, frame):
        """Lift a glass of water to the cat's mouth."""
        c = self.canvas
        phase = frame % 12
        lift = 13.5 * (1 - math.cos(math.tau * phase / 12))
        y = 141 - lift
        # Keep the arm connected to the shoulder as the paw lifts.
        c.create_line(139, 133, 115, y + 20, fill=DARK_FUR,
                      width=15, capstyle="round", tags="panda")
        c.create_polygon(89, y, 114, y, 110, y + 28, 93, y + 28,
                         fill="#e6f6ff", outline="#366887", width=2,
                         tags="panda")
        c.create_polygon(92, y + 10, 111, y + 10, 109, y + 26,
                         94, y + 26, fill="#52b6ed", tags="panda")
        self._oval(107, y + 13, 123, y + 28, DARK_FUR)

    def _book(self, frame):
        """Hold an open book and turn a page once per cycle."""
        c = self.canvas
        c.create_polygon(66, 135, 100, 143, 134, 135, 134, 170,
                         100, 179, 66, 170, fill="#fff4d9",
                         outline="#655491", width=3, tags="panda")
        c.create_line(100, 143, 100, 179, fill="#655491", width=2,
                      tags="panda")
        for y in (148, 155, 162):
            c.create_line(74, y, 93, y + 5, fill="#a38f75", tags="panda")
            c.create_line(107, y + 5, 126, y, fill="#a38f75", tags="panda")
        # The lifted corner crosses the spine during a page turn.
        phase = frame % 12
        if phase >= 7:
            x = 128 - (phase - 7) * 14
            c.create_polygon(100, 143, x, 134, x, 160, 100, 179,
                             fill=WHITE, outline="#a38f75", tags="panda")
        self._oval(59, 145, 76, 163, DARK_FUR)
        # The reading paw moves along the page before turning it.
        paw_y = 145 + min(phase, 11 - phase)
        self._oval(124, paw_y, 141, paw_y + 18, DARK_FUR)

    def _bamboo(self, lift):
        c = self.canvas
        y = 135 - lift
        c.create_rectangle(70, y, 135, y + 10, fill="#6dbf5a",
                           outline="#3d7a30", width=2, tags="panda")
        for x in (85, 102, 119):
            c.create_line(x, y, x, y + 10, fill="#3d7a30", width=2,
                          tags="panda")
        c.create_polygon(131, y, 139, y - 14, 150, y - 17, 143, y - 6,
                         fill="#4a9942", tags="panda")
        # The paws move with the stalk and overlap it.
        self._oval(66, y - 5, 82, y + 15, DARK_FUR)
        self._oval(119, y - 5, 135, y + 15, DARK_FUR)



# ---------- standalone test ----------
if __name__ == "__main__":
    root = tk.Tk()
    root.title("PandaPal | Animation test")
    canvas = tk.Canvas(root, width=200, height=200, bg="#e9f5e1",
                       highlightthickness=0)
    canvas.pack()

    anim = Animation(root, canvas, on_move=lambda dx: print("move", dx))
    anim.start()

    selections = []
    for label, choices, current, select in (
        ("Action", STATES, anim.state, anim.set_state),
        ("Mood", MOODS, anim.mood, anim.set_mood),
    ):
        # Independent selections show which state and mood are active.
        selected = tk.StringVar(root, value=current)
        selections.append(selected)
        group = tk.LabelFrame(root, text=label, padx=6, pady=4)
        group.pack(padx=8, pady=4, fill="x")
        for choice in choices:
            button = tk.Radiobutton(
                group, text=choice.title(), value=choice, variable=selected,
                indicatoron=False,
                command=lambda value=choice, setter=select: setter(value),
            )
            button.pack(side="left")

    root.mainloop()
