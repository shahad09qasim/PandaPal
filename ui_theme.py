"""Shared StudyCat colors, rounded surfaces, and control styles."""
import math
import tkinter as tk
from tkinter import ttk

CREAM = "#faf7f3"
PAPER = "#fffdfb"
INK = "#172923"
MUTED = "#52655e"
SAGE = "#356454"
SAGE_LIGHT = "#e8f0e8"
BLUSH = "#f8ece6"
LILAC = "#f1edf7"
WARM_INK = "#6d483d"
FONT = "Segoe UI Variable Text"


def rounded_image(color, corner=8):
    diameter = corner * 2 + 3
    picture = tk.PhotoImage(width=diameter, height=diameter)
    for y in range(diameter):
        distance = max(corner - y, y - (diameter - corner - 1), 0)
        inset = math.ceil(corner - math.sqrt(corner * corner - distance * distance))
        picture.put(color, to=(inset, y, diameter - inset, y + 1))
    return picture


class Card(tk.Frame):
    """A solid surface with consistent padding for its contents."""

    def __init__(self, parent, color=PAPER, padding=20):
        super().__init__(parent, bg=color, padx=padding, pady=padding)
        self.body = self


def configure_style(root):
    """Install shared colors and keyboard-aware flat buttons for both pages."""
    style = ttk.Style(root)
    style.theme_use("clam")
    images = []
    for name, colors, foreground in (
        ("Primary", ("#46705d", "#365a49", "#3f664f", "#e8ece6", "#315441"), "#ffffff"),
        ("Quiet", ("#f4eee8", "#eaded5", "#ebdbd2", "#f1ebe6", "#e3d4ca"), INK),
        ("Hero", ("#46705d", "#365a49", "#3f664f", "#d7e4d8", "#2c4d3e"), "#ffffff"),
        ("OnHero", ("#f6faf5", "#dce9de", "#d7e6d8", "#e0ebe0", "#d1e3d3"), INK),
        ("Choice", ("#fdf6f1", "#f6e8df", "#edd7cd", "#f4e9e4", "#ecd9ce"), INK),
        ("Nav", (CREAM, "#f0eaf5", "#eae2f2", "#f1ecea", "#e7dcf0"), INK),
        ("Mood", ("#f5f0f9", "#eee4f5", "#e6d8ef", "#f2edf4", "#e7d9ef"), "#463751"),
    ):
        normal, active, selected, disabled, focus = [rounded_image(color) for color in colors]
        images.extend((normal, active, selected, disabled, focus))
        element = name + ".surface"
        style.element_create(element, "image", normal, ("disabled", disabled),
                             ("selected", selected), ("focus", focus), ("active", active),
                             border=9, sticky="nsew")
        for widget, label in (("TButton", "Button.label"), ("TRadiobutton", "Radiobutton.label")):
            key = f"{name}.{widget}"
            style.layout(key, [(element, {"sticky": "nsew", "children": [
                ("Button.padding", {"sticky": "nsew", "children": [(label, {"sticky": ""})]})
            ]})])
            backdrop = {
                "Hero": SAGE_LIGHT, "OnHero": SAGE_LIGHT, "Nav": CREAM, "Choice": BLUSH
            }.get(name, PAPER)
            style.configure(key, padding=(12, 6), background=backdrop,
                            foreground=foreground, font=(FONT, 10, "bold"))
            dim = "#52665a"
            style.map(key, foreground=[("disabled", dim)])
    root.study_style_images = images
    style.configure("TCombobox", padding=7, arrowsize=13, arrowcolor=SAGE,
                    bordercolor="#d7e3dc", lightcolor="#d7e3dc", darkcolor="#d7e3dc",
                    fieldbackground="#f2f5f2", foreground=INK, background="#f2f5f2")
    style.map("TCombobox", fieldbackground=[("readonly", "#f2f5f2")],
              selectbackground=[("readonly", "#f2f5f2")], selectforeground=[("readonly", INK)])
    style.configure("Study.Horizontal.TProgressbar", background="#7da78e",
                    troughcolor="#d1e1d3", bordercolor="#d1e1d3", thickness=8,
                    lightcolor="#7da78e", darkcolor="#7da78e")
    style.configure("Horizontal.TScale", background="#f3edf7", troughcolor="#e6daee",
                    bordercolor="#e6daee", lightcolor="#f3edf7", darkcolor="#d5c6df")
