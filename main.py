"""Study Cat - run this file to start the program.

Two windows open:
  - the control panel (this file): set the plan, see the timer
  - the cat window (cat_window.py): only the cat, no background

Which cat is used?
  - If the "art" folder has our PNG drawings, SpriteCat shows them.
  - Otherwise CatHead draws the cat with shapes.

The control panel also has the CatPal feature (mood_panel.py): tell the cat
how you feel and listen to music. It uses our teammate's classes from the
"catpal" folder.
"""
import os
import sys
import tkinter as tk
import traceback
from time import monotonic
from tkinter import messagebox, ttk

from app_paths import find_art_folder, resource, user_data_folder
from app_settings import AppSettings
from cat_head import COATS, CatHead
from cat_sprite import SpriteCat
from cat_window import CatWindow
from journal_panel import JournalPanel
from mood_panel import MoodPanel
from study_journal import StudyJournal
from study_session import StudySession
from ui_theme import BLUSH, CREAM, FONT, INK, LILAC, MUTED, PAPER, SAGE, SAGE_LIGHT, WARM_INK, Card, configure_style

ART_FOLDER = find_art_folder()
# How the cat reacts to a mood while no study plan is running.
# A mood that is not in this list leaves the cat in its normal "idle" state.
MOOD_CAT_STATES = {"happy": "happy", "tired": "sleep", "sad": "sad",
                   "stressed": "calm", "angry": "angry"}


class App:
    """The control panel. It connects the plan, the timer and the cat."""

    def __init__(self, root):
        self.root = root
        root.title("Study Cat")
        root.configure(bg=CREAM)
        root.minsize(780, 570)
        root.geometry("850x610")
        root.option_add("*Font", (FONT, 10))
        self.last_tick = monotonic()
        root.protocol("WM_DELETE_WINDOW", self.close)

        self.settings = AppSettings()       # remembers our choices
        self.session = StudySession()
        self.journal = StudyJournal(self.settings)
        self.active_task = None
        self.unsaved_focus = 0
        self.celebration_until = 0
        self.cat_action = None
        self.action_started = 0
        self.timer_job = None
        self.milk_job = None
        self.celebration_job = None
        self.make_cat()
        self.make_controls()

        self.count_down()

    # ---------- building the windows ----------
    def make_cat(self):
        self.cat_window = CatWindow(
            self.root, on_close=self.close, on_pet=self.pet_cat,
            on_open=self.open_dashboard, on_pause=self.pause_plan,
            pause_label=self.pause_menu_label, on_milk=self.drink_milk,
        )
        canvas = self.cat_window.canvas
        self.sprite_cat = SpriteCat(self.root, canvas, ART_FOLDER)
        coat = self.settings.get("cat_color")
        if self.sprite_cat.has_art() and coat in (None, "Custom artwork"):
            self.cat = self.sprite_cat
            self.cat_window.set_size(*self.sprite_cat.get_size())
        else:
            self.cat = CatHead(self.root, canvas)
            self.cat.set_coat(coat)
        self.cat.start()

    def pet_cat(self):
        self.mood_panel.play_meow()

    def make_controls(self):
        self.root.option_add("*Label.foreground", INK)
        self.root.option_add("*Label.background", PAPER)
        self.root.option_add("*Frame.background", PAPER)
        configure_style(self.root)
        header = tk.Frame(self.root, bg=CREAM)
        header.pack(fill="x", padx=28, pady=(22, 18))
        mark = tk.Canvas(header, width=39, height=39, bg=CREAM, highlightthickness=0)
        mark.pack(side="left", padx=(0, 9))
        mark.create_oval(2, 2, 37, 37, fill=SAGE, outline="")
        for x, y in ((11, 14), (16, 10), (22, 10), (27, 14)):
            mark.create_oval(x - 2, y - 2, x + 2, y + 3, fill="#ddf4e5", outline="")
        mark.create_oval(13, 19, 26, 29, fill="#ddf4e5", outline="")
        tk.Label(header, text="StudyCat", bg=CREAM, fg=INK,
                 font=(FONT, 22, "bold")).pack(side="left")

        nav = tk.Frame(header, bg=CREAM)
        nav.pack(side="right")
        style = ttk.Style(self.root)
        style.layout("Pages.TNotebook.Tab", [])
        style.configure("Pages.TNotebook", tabmargins=0, borderwidth=0, background=CREAM)
        pages = ttk.Notebook(self.root, style="Pages.TNotebook")
        self.page_stack = pages
        pages.pack(fill="both", expand=True, padx=28, pady=(0, 12))
        self.page = tk.StringVar(self.root, value="Focus")
        self.current_page = None
        focus = tk.Frame(pages, bg=CREAM)
        mood = tk.Frame(pages, bg=CREAM)
        journal_page = tk.Frame(pages, bg=CREAM)
        companion = tk.Frame(pages, bg=CREAM)
        self.pages = {"Focus": focus, "Tasks": journal_page,
                      "Mood & music": mood, "Companion": companion}
        for title, panel in self.pages.items():
            pages.add(panel, text=title)
            ttk.Radiobutton(nav, text=title, value=title, variable=self.page,
                            style="Nav.TRadiobutton", command=self.show_page).pack(side="left", padx=2)
        focus.columnconfigure(0, weight=3, uniform="focus")
        focus.columnconfigure(1, weight=2, uniform="focus")
        focus.rowconfigure(0, weight=1)

        timer_card = Card(focus, SAGE_LIGHT, padding=23)
        timer_card.grid(row=0, column=0, sticky="nsew", padx=(0, 14))
        timer = timer_card.body
        tk.Label(timer, text="Focus timer", bg=SAGE_LIGHT, fg=MUTED,
                 font=(FONT, 12, "bold")).pack(anchor="w")
        self.big_label = tk.Label(timer, bg=SAGE_LIGHT, fg=INK,
                                  font=(FONT, 55, "bold"))
        self.big_label.pack(pady=(18, 0))
        self.small_label = tk.Label(timer, bg=SAGE_LIGHT, fg=MUTED,
                                    wraplength=315, justify="left")
        self.small_label.pack()
        self.progress = ttk.Progressbar(timer, maximum=100,
                                       style="Study.Horizontal.TProgressbar")
        self.progress.pack(fill="x", pady=(18, 10))
        self.stats_label = tk.Label(timer, bg=SAGE_LIGHT, fg=MUTED, justify="left")
        self.stats_label.pack(anchor="w")
        self.task_status = tk.Label(timer, bg=SAGE_LIGHT, fg=MUTED, anchor="w",
                                    wraplength=260, justify="left")
        self.task_status.pack(fill="x", pady=(5, 0))
        buttons = tk.Frame(timer, bg=SAGE_LIGHT)
        buttons.pack(fill="x", side="bottom", pady=(14, 0))
        self.start_button = ttk.Button(buttons, text="Start", style="Hero.TButton",
                                       command=self.start_plan)
        self.pause_button = ttk.Button(buttons, text="Pause", style="OnHero.TButton", command=self.pause_plan)
        self.stop_button = ttk.Button(buttons, text="Reset", style="OnHero.TButton", command=self.stop_plan)
        self.action_button = ttk.Button(buttons, style="OnHero.TButton", command=self.press_action)
        for column, button in enumerate((self.start_button, self.pause_button, self.stop_button)):
            buttons.columnconfigure(column, weight=1)
            button.grid(row=0, column=column, sticky="ew", padx=2)
        self.action_button.grid(row=1, column=0, columnspan=3, sticky="ew", padx=2, pady=(6, 0))

        plan_card = Card(focus, BLUSH, padding=20)
        plan_card.grid(row=0, column=1, sticky="nsew")
        plan = plan_card.body
        tk.Label(plan, text="Study plan", bg=BLUSH, font=(FONT, 17, "bold")).pack(anchor="w", pady=(0, 9))
        self.study_box = self.add_number_box(plan, "Focus (min)", "study_minutes")
        self.rest_box = self.add_number_box(plan, "Break (min)", "rest_minutes")
        self.hours_box = self.add_number_box(plan, "Total study (h)", "total_hours")

        tk.Label(plan, text="During breaks", bg=BLUSH, fg=WARM_INK,
                 font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(14, 2))
        self.activity = tk.StringVar(self.root, value=self.settings.get("break_activity"))
        self.break_preview = tk.StringVar(self.root)
        self.break_buttons = {}
        for label, value in (("Sleep", "sleep"), ("Yarn ball", "play"),
                             ("Alternate", "mix")):
            button = ttk.Radiobutton(plan, text=label, value=value,
                                     variable=self.break_preview, style="Choice.TRadiobutton",
                                     command=lambda activity=value: self.choose_break(activity))
            button.pack(fill="x", pady=3)
            self.break_buttons[value] = button
        self.break_hint = tk.Label(plan, bg=BLUSH, fg=WARM_INK, anchor="w")
        self.break_hint.pack(fill="x", pady=(3, 0))

        self.mood_panel = MoodPanel(mood, self.settings, on_mood=self.on_mood_changed,
                                    on_milk=self.drink_milk)
        self.mood_panel.pack(fill="both", expand=True)
        self.journal_panel = JournalPanel(journal_page, self.journal, self.celebrate_task,
                                          self.end_celebration)
        self.journal_panel.pack(fill="both", expand=True)
        self.make_companion_controls(companion)
        self.cat_hint = tk.Label(self.root, bg=CREAM, fg=MUTED)
        self.cat_hint.pack(anchor="w", padx=28, pady=(0, 10))
        self.update_cat_hint()
        self.show_page()
        self.update_cat_view()

    def show_page(self):
        title = self.page.get()
        if title == self.current_page:
            return
        self.page_stack.select(self.pages[title])
        self.current_page = title
        if title == "Tasks":
            self.journal_panel.refresh_tasks()
            self.journal_panel.refresh_summary()
        elif title == "Focus":
            self.update_timer_view()

    def open_dashboard(self):
        self.root.deiconify()
        self.root.lift()
        self.page.set("Focus")
        self.show_page()

    def pause_menu_label(self):
        if not self.session.is_running():
            return None
        return "Resume timer" if self.session.paused else "Pause timer"

    def make_companion_controls(self, parent):
        card = Card(parent, LILAC)
        card.pack(fill="both", expand=True)
        tk.Label(card.body, text="Your study companion", bg=LILAC, fg=INK,
                 font=(FONT, 17, "bold")).pack(anchor="w", pady=(0, 14))
        tk.Label(card.body, text="Name", bg=LILAC, fg=INK).pack(anchor="w")
        self.cat_name_input = tk.Entry(card.body, width=24, bd=6, relief="flat",
                                       bg=PAPER, fg=INK)
        self.cat_name_input.insert(0, self.settings.get("cat_name"))
        self.cat_name_input.pack(anchor="w", pady=(2, 12))
        tk.Label(card.body, text="Coat color", bg=LILAC, fg=INK).pack(anchor="w")
        coats = list(COATS)
        if self.sprite_cat.has_art():
            coats.append("Custom artwork")
        self.coat_box = ttk.Combobox(card.body, state="readonly", values=coats, width=22)
        current = "Custom artwork" if self.cat is self.sprite_cat else self.settings.get("cat_color")
        self.coat_box.set(current if current in coats else "Ginger")
        self.coat_box.pack(anchor="w", pady=(2, 12))
        ttk.Button(card.body, text="Save companion", style="Primary.TButton",
                   command=self.save_companion).pack(anchor="w")
        self.companion_feedback = tk.Label(card.body, bg=LILAC, fg=INK)
        self.companion_feedback.pack(anchor="w", pady=(5, 0))
        self.mute_effects = tk.BooleanVar(self.root, value=self.settings.get("mute_effects"))
        tk.Checkbutton(card.body, text="Mute sound effects", variable=self.mute_effects,
                       command=self.save_effects_preference, bg=LILAC, fg=INK,
                       activebackground=LILAC, selectcolor=PAPER,
                       highlightthickness=0).pack(anchor="w", pady=(12, 0))

    def save_effects_preference(self):
        muted = self.mute_effects.get()
        self.settings.set("mute_effects", muted)
        if muted:
            self.mood_panel.stop_meow()

    def update_cat_hint(self):
        name = self.settings.get("cat_name")
        self.cat_hint.config(text=f"Click {name} to hear a meow. Right-click for timer controls.")

    def save_companion(self):
        name = self.cat_name_input.get().strip()
        if not 1 <= len(name) <= 30:
            self.companion_feedback.config(text="Enter a name between 1 and 30 characters.")
            return
        coat = self.coat_box.get()
        self.settings.set("cat_name", name)
        self.settings.set("cat_color", coat)
        if coat == "Custom artwork":
            next_cat = self.sprite_cat
            size = next_cat.get_size()
        else:
            next_cat = self.cat
            if next_cat is self.sprite_cat:
                next_cat = CatHead(self.root, self.cat_window.canvas)
            next_cat.set_coat(coat)
            size = (200, 200)
        if next_cat is not self.cat:
            self.cat.stop()
            self.cat = next_cat
            self.cat.start()
        self.cat_window.set_size(*size)
        self.cat.draw()
        self.update_screen()
        self.update_cat_hint()
        self.companion_feedback.config(text="Companion saved.")

    def choose_break(self, activity):
        choice = None if self.cat_action == ("break", activity) else activity
        self.activity.set(choice or "idle")
        if self.session.is_running():
            self.session.break_activity = self.activity.get()
        self.settings.set("break_activity", self.activity.get())
        self.set_cat_action(("break", choice) if choice else None)

    def drink_milk(self):
        action = ("mood", "milk")
        self.set_cat_action(None if self.cat_action == action else action)
        if self.cat_action == action:
            self.milk_job = self.root.after(3000, self.finish_milk)

    def finish_milk(self):
        self.milk_job = None
        if self.cat_action == ("mood", "milk"):
            self.set_cat_action(None)

    def set_cat_action(self, action):
        if self.milk_job is not None:
            self.root.after_cancel(self.milk_job)
            self.milk_job = None
        self.cat_action = action
        self.action_started = monotonic()
        self.end_celebration()

    def sync_cat_controls(self):
        group, value = self.cat_action or (None, None)
        preview = value if group == "break" else ""
        if self.break_preview.get() != preview:
            self.break_preview.set(preview)
        self.mood_panel.show_mood(value if group == "mood" else None)
        choices = {"sleep": "Sleep", "play": "Yarn ball", "mix": "Alternate", "idle": "None"}
        hint = f"Break activity: {choices.get(self.activity.get(), 'None')}"
        if self.break_hint.cget("text") != hint:
            self.break_hint.config(text=hint)

    def celebrate_task(self):
        self.celebration_until = monotonic() + 2.5
        self.update_screen()
        self.mood_panel.play_meow()
        if self.celebration_job is not None:
            self.root.after_cancel(self.celebration_job)
        self.celebration_job = self.root.after(2500, self.finish_celebration)

    def finish_celebration(self):
        self.celebration_job = None
        self.end_celebration()

    def end_celebration(self):
        if self.celebration_job is not None:
            self.root.after_cancel(self.celebration_job)
            self.celebration_job = None
        self.celebration_until = 0
        self.update_screen()

    def add_number_box(self, parent, text, setting):
        row = tk.Frame(parent, bg=BLUSH)
        row.pack(fill="x", pady=(8, 0))
        tk.Label(row, text=text, bg=BLUSH, fg=WARM_INK).pack(side="left")
        box = tk.Entry(row, width=7, justify="center", relief="flat", bd=5,
                       bg="#fffbf8", fg=INK, insertbackground=INK,
                       highlightthickness=1, highlightbackground="#e5d1c7",
                       highlightcolor="#65917d", font=(FONT, 11, "bold"))
        box.insert(0, self.settings.get(setting))
        box.pack(side="right")
        return box

    # ---------- buttons ----------
    def start_plan(self):
        try:
            study = float(self.study_box.get())
            rest = float(self.rest_box.get())
            hours = float(self.hours_box.get())
            self.session.start(study, rest, hours, self.activity.get())
        except ValueError as error:
            messagebox.showwarning("Check your plan", str(error), parent=self.root)
            return
        self.last_tick = monotonic()
        self.active_task = self.journal_panel.selected_open_task()
        self.save_plan()
        self.set_cat_action(None)

    def save_plan(self):
        """Remember the plan, so it is filled in again next time."""
        self.settings.set("study_minutes", self.study_box.get())
        self.settings.set("rest_minutes", self.rest_box.get())
        self.settings.set("total_hours", self.hours_box.get())
        self.settings.set("break_activity", self.activity.get())

    def on_mood_changed(self, mood):
        """A second press clears the current reaction."""
        action = ("mood", mood)
        self.set_cat_action(None if self.cat_action == action else action)

    def close(self):
        """Stop the music, then close the program."""
        self.advance_clock()
        self.save_journal()
        for job in (self.timer_job, self.milk_job, self.celebration_job):
            if job is not None:
                self.root.after_cancel(job)
        self.cat.stop()
        self.mood_panel.shutdown()
        self.root.destroy()

    def press_action(self):
        self.advance_clock()
        self.last_tick = monotonic()
        status = self.session.status
        if status == "studying" or status == "overtime":
            self.session.finish_block()
            if self.session.status == "finished":
                self.journal.record(sessions=1)
            self.save_journal()
            self.journal_panel.refresh_summary()
        elif status == "resting" or status == "waiting":
            self.session.resume()
        self.update_screen()

    def pause_plan(self):
        self.advance_clock()
        self.session.toggle_pause()
        self.save_journal()
        self.last_tick = monotonic()
        self.update_screen()

    def stop_plan(self):
        self.advance_clock()
        self.save_journal()
        self.session.reset()
        self.active_task = None
        self.set_cat_action(None)

    # ---------- the timer ----------
    def save_journal(self):
        self.journal.save()
        self.unsaved_focus = 0

    def advance_clock(self):
        elapsed = int(monotonic() - self.last_tick)
        if elapsed:
            previous = self.session.status
            prior_focus = self.session.focus_seconds
            self.session.tick(elapsed)
            focused = self.session.focus_seconds - prior_focus
            if focused:
                self.journal.record(focus_seconds=focused, task_id=self.active_task)
                self.unsaved_focus += focused
                if self.unsaved_focus >= 30:
                    self.save_journal()
            self.last_tick += elapsed
            if previous != self.session.status and self.session.status in ("waiting", "overtime"):
                self.root.bell()
        return elapsed

    def count_down(self):
        """Refresh the timer and companion when elapsed time changes them."""
        if self.advance_clock():
            if (self.session.is_running() and not self.session.paused
                    or self.cat_action == ("break", "mix")):
                self.update_screen()
            if self.current_page == "Tasks":
                self.journal_panel.refresh_summary()
        self.timer_job = self.root.after(200, self.count_down)

    def update_screen(self):
        if self.current_page == "Focus":
            self.update_timer_view()
        self.update_cat_view()

    def update_timer_view(self):
        session = self.session
        status = session.status
        total_blocks = len(session.blocks)

        if status == "ready":
            self.big_label.config(text=self.clock(0), fg=INK)
            self.small_label.config(text="Set your plan and press Start")
        elif status == "studying":
            self.big_label.config(text=self.clock(session.seconds_left), fg=INK)
            self.small_label.config(text="Studying: block %d of %d"
                                    % (session.block_number, total_blocks))
        elif status == "overtime":
            self.big_label.config(text="+" + self.clock(session.late_seconds),
                                  fg="#8a4836")
            self.small_label.config(text="Time is up! Press \"I finished the block\"")
        elif status == "resting":
            self.big_label.config(text=self.clock(session.seconds_left), fg=SAGE)
            self.small_label.config(text="Break time! (next: block %d of %d)"
                                    % (session.block_number + 1, total_blocks))
        elif status == "waiting":
            self.big_label.config(text="+" + self.clock(session.late_seconds),
                                  fg="#8a4836")
            self.small_label.config(text="The break is over. The cat is waiting!")
        elif status == "finished":
            self.big_label.config(text="Done", fg=SAGE)
            self.small_label.config(text="You studied %s" % self.total_time())

        # buttons that do not make sense right now are switched off
        running = session.is_running()
        self.set_button(self.start_button, not running)
        self.set_button(self.stop_button, status != "ready")
        self.set_button(self.pause_button, running)
        self.pause_button.config(text="Resume" if session.paused else "Pause")
        self.progress["value"] = session.progress
        task = self.journal.tasks.get(self.active_task)
        title = task["title"] if task else ""
        if len(title) > 36:
            title = title[:35] + "\u2026"
        self.task_status.config(text=f"Task: {title}" if title else "")
        self.stats_label.config(
            text=f"Blocks  {session.completed_blocks}/{total_blocks}"
                 f"   |   Focus  {self.clock(session.focus_seconds)}")
        if session.paused:
            self.small_label.config(text="Paused • Press Resume to continue")
        if status == "resting" or status == "waiting":
            self.action_button.config(text="Back to studying", state="normal")
        elif status == "studying" or status == "overtime":
            self.action_button.config(text="I finished the block", state="normal")
        else:
            self.action_button.config(text="I finished the block", state="disabled")

        if session.paused:
            self.set_button(self.action_button, False)

    def update_cat_view(self):
        session = self.session
        now = monotonic()
        if self.cat_action == ("mood", "milk") and now - self.action_started >= 3:
            self.cat_action = None
        self.sync_cat_controls()
        self.cat.celebrating = now < self.celebration_until and self.cat_action != ("mood", "milk")
        cat_state = session.get_cat_state()
        if self.cat.celebrating:
            cat_state = "happy"
        elif self.cat_action is not None:
            group, value = self.cat_action
            if group == "break":
                if value == "mix":
                    cat_state = ("sleep", "play")[int((now - self.action_started) / 1.5) % 2]
                else:
                    cat_state = value
            else:
                cat_state = "milk" if value == "milk" else MOOD_CAT_STATES[value]
        self.cat.set_state(cat_state)

    def set_button(self, button, enabled):
        if enabled:
            button.config(state="normal")
        else:
            button.config(state="disabled")

    def clock(self, seconds):
        return "%02d:%02d" % (seconds // 60, seconds % 60)

    def total_time(self):
        return self.clock(self.session.focus_seconds)


def save_error_log(text):
    """Write a crash message to a file, because the .exe has no console."""
    path = os.path.join(user_data_folder(), "error.log")
    try:
        with open(path, "a") as file:
            file.write(text + "\n")
    except OSError:
        pass
    return path


def main():
    if "--selftest" in sys.argv:        # StudyCat.exe --selftest
        from selftest import run_selftest
        run_selftest()
        return

    root = tk.Tk()
    try:
        root.iconbitmap(resource("icon", "studycat.ico"))   # the cat icon
    except tk.TclError:
        pass                                                # no icon: no problem
    App(root)
    root.mainloop()


if __name__ == "__main__":
    try:
        main()
    except Exception:
        log_path = save_error_log(traceback.format_exc())
        messagebox.showerror("Study Cat", "Sorry, something went wrong.\n"
                             "Details were saved in:\n" + log_path)
