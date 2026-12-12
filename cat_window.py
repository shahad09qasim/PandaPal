"""A window that shows only the cat (no title bar, no background).

It uses a trick: the window background is painted in one special color
("KEY_COLOR") and Windows is told to make that color see-through.
So nothing is visible except what we draw on top of it.
(-transparentcolor works on Windows only.)
"""
import tkinter as tk

# This color must NOT be used anywhere in the cat's drawings.
KEY_COLOR = "#ff00ff"


class CatWindow:
    """A small always-on-top window with a see-through background."""

    def __init__(self, parent, width=200, height=200, on_close=None, on_pet=None,
                 on_open=None, on_pause=None, pause_label=None, on_milk=None):
        self.window = tk.Toplevel(parent)
        self.window.overrideredirect(True)              # no title bar
        self.window.attributes("-topmost", True)        # stay above other windows
        self.window.attributes("-transparentcolor", KEY_COLOR)
        self.window.config(bg=KEY_COLOR)

        self.canvas = tk.Canvas(self.window, width=width, height=height,
                                bg=KEY_COLOR, highlightthickness=0)
        self.canvas.pack()

        # Without a title bar we move the window by dragging the cat.
        self.drag_origin = None
        self.dragging = False
        self.on_pet = on_pet
        self.canvas.bind("<ButtonPress-1>", self.start_drag)
        self.canvas.bind("<B1-Motion>", self.do_drag)
        self.canvas.bind("<ButtonRelease-1>", self.end_drag)

        # right click on the cat opens a small menu
        self.menu = tk.Menu(self.window, tearoff=0)
        self.pause_label = pause_label
        if on_open is not None:
            self.menu.add_command(label="Open study dashboard", command=on_open)
        if on_pause is not None:
            self.menu.add_command(label="Pause timer", command=on_pause)
        self.pause_menu_index = self.menu.index("end") if on_pause is not None else None
        if on_milk is not None:
            self.menu.add_command(label="Drink milk", command=on_milk)
        self.menu.add_command(label="Quit", command=on_close or parent.destroy)
        self.canvas.bind("<Button-3>", self.show_menu)

        self.move_to_corner(width, height)

    def move_to_corner(self, width, height):
        """Start in the bottom right corner of the screen."""
        x = self.window.winfo_screenwidth() - width - 30
        y = self.window.winfo_screenheight() - height - 90
        self.window.geometry("+%d+%d" % (x, y))

    def set_size(self, width, height):
        """Used when our own drawings have a different size."""
        self.canvas.config(width=width, height=height)

    def start_drag(self, event):
        self.drag_origin = (event.x_root, event.y_root,
                            self.window.winfo_x(), self.window.winfo_y())
        self.dragging = False

    def do_drag(self, event):
        if self.drag_origin is None:
            return
        mouse_x, mouse_y, window_x, window_y = self.drag_origin
        dx = event.x_root - mouse_x
        dy = event.y_root - mouse_y
        self.dragging = self.dragging or max(abs(dx), abs(dy)) >= 5
        if self.dragging:
            self.window.geometry(f"{window_x + dx:+d}{window_y + dy:+d}")

    def end_drag(self, event):
        if self.drag_origin is None:
            return
        self.do_drag(event)
        self.drag_origin = None
        if not self.dragging and self.on_pet is not None:
            self.on_pet()

    def show_menu(self, event):
        if self.pause_menu_index is not None and self.pause_label is not None:
            label = self.pause_label()
            self.menu.entryconfigure(self.pause_menu_index, label=label or "Pause timer",
                                     state="normal" if label else "disabled")
        self.menu.tk_popup(event.x_root, event.y_root)
