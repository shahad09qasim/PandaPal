"""The parent class of every cat in the project.

BaseCat knows WHEN to draw (state, frame counter, timer loop).
The child classes decide HOW to draw:
  CatHead   (cat_head.py)   - draws the cat with Tkinter shapes
  SpriteCat (cat_sprite.py) - shows our own PNG drawings
"""

from math import cos, pi, sin

# The states the cat can be in.
#   idle  - awake and waiting for us to start
#   study - studying together with us
#   sleep - napping during a break
#   play  - playing with a ball of yarn during a break
#   angry - the break is over but we did not come back yet
#   happy - we finished all the studying
STATES = ("idle", "study", "sleep", "play", "angry", "happy", "sad", "calm", "milk")


class BaseCat:
    """Keeps the state and calls draw() again and again."""

    def __init__(self, root, canvas, delay=80):
        self.root = root
        self.canvas = canvas
        self.delay = delay          # milliseconds between two frames
        self.state = "idle"
        self.celebrating = False
        self.frame = 0              # counts the frames since the state began
        self.running = False
        self.job = None

    def set_state(self, state):
        """Change what the cat is doing."""
        if state in STATES and state != self.state:
            self.state = state
            self.frame = 0
            self.draw()    # show the new pose right away

    def start(self):
        if not self.running:
            self.running = True
            self.tick()

    def stop(self):
        self.running = False
        if self.job is not None:
            self.root.after_cancel(self.job)
            self.job = None

    def tick(self):
        """Draw one frame, then ask Tkinter to call us again."""
        if not self.running:
            return
        self.draw()
        self.frame += 1
        self.job = self.root.after(self.delay, self.tick)

    def draw_milk_bowl(self, center, top, scale=1):
        """Draw a small bowl at the bottom of the current pose."""
        def point(x, y):
            return center + x * scale, top + y * scale

        bowl_color = "#9f85b6"
        outline = "#5f4c72"
        self.canvas.create_polygon(
            *point(-36, 4), *point(-25, 21), *point(25, 21), *point(36, 4),
            fill=bowl_color, outline=outline, width=2, tags=("cat", "milk"))
        self.canvas.create_oval(*point(-36, -2), *point(36, 11),
                                fill="#f3e6fb", outline=outline, width=2,
                                tags=("cat", "milk"))
        self.canvas.create_oval(*point(-29, 3), *point(29, 8),
                                fill="#fffdf6", outline="#fffdf6",
                                tags=("cat", "milk"))

    def draw_celebration(self, width, height):
        if not self.celebrating:
            return
        scale = min(width, height) / 200
        y = (25 - 7 * sin(self.frame / 3)) * scale
        center = width / 2
        points = []
        for point in range(10):
            radius = (13 if point % 2 == 0 else 6) * scale
            angle = point * pi / 5 - pi / 2
            points.extend((center + radius * cos(angle), y + radius * sin(angle)))
        self.canvas.create_polygon(points, fill="#ffd879", outline="#af782c", width=2,
                                   tags=("cat", "celebration"))

    def draw(self):
        """Child classes replace this method with their own drawing."""
        pass
