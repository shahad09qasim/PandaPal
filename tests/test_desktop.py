"""Windows GUI/audio integration check. Run with python -m tests.test_desktop."""
import os
import tempfile
import tkinter as tk
from types import SimpleNamespace
import unittest
from unittest.mock import patch

import pygame

from app_paths import resource
from app_settings import AppSettings
from cat_sprite import SpriteCat
from main import App
from study_journal import StudyJournal


class DesktopTest(unittest.TestCase):
    def test_mouse_buttons_and_reading_glasses(self):
        with tempfile.TemporaryDirectory() as folder, patch.dict(os.environ, {"APPDATA": folder}):
            root = tk.Tk()
            app = App(root)

            def render():
                root.after(1600, root.quit)
                root.mainloop()

            def click(button):
                if not button.winfo_ismapped():
                    render()
                self.assertTrue(button.winfo_ismapped(), button.cget("text"))
                x, y = button.winfo_width() // 2, button.winfo_height() // 2
                button.event_generate("<Enter>", x=x, y=y)
                button.event_generate("<ButtonPress-1>", x=x, y=y)
                button.event_generate("<ButtonRelease-1>", x=x, y=y)

            try:
                render()
                for choice, state in (("sleep", "sleep"), ("play", "play"), ("mix", "sleep")):
                    click(app.break_buttons[choice])
                    self.assertEqual(app.cat.state, state)
                    click(app.break_buttons[choice])
                    self.assertEqual(app.cat.state, "idle")

                click(app.start_button)
                self.assertEqual(app.cat.state, "study")
                for frame in (0, 19, 38, 39):
                    app.cat.frame = frame
                    app.cat.draw()
                    canvas = app.cat.canvas
                    lenses = canvas.find_withtag("glasses_lens")
                    bridges = canvas.find_withtag("glasses_bridge")
                    arms = canvas.find_withtag("glasses_arm")
                    self.assertEqual((len(lenses), len(bridges), len(arms)), (2, 1, 2))
                    left, right = (canvas.coords(lens) for lens in lenses)
                    x1, y1, _, _, x2, y2 = canvas.coords(bridges[0])
                    self.assertAlmostEqual(x1, left[2])
                    self.assertAlmostEqual(x2, right[0])
                    self.assertAlmostEqual(y1, (left[1] + left[3]) / 2)
                    self.assertAlmostEqual(y2, (right[1] + right[3]) / 2)
                    self.assertAlmostEqual(canvas.coords(arms[0])[0], left[0])
                    self.assertAlmostEqual(canvas.coords(arms[1])[0], right[2])

                click(app.pause_button)
                self.assertTrue(app.session.paused)
                click(app.pause_button)
                self.assertFalse(app.session.paused)
                click(app.action_button)
                self.assertEqual(app.session.status, "resting")
                click(app.action_button)
                self.assertEqual(app.session.status, "studying")
                click(app.stop_button)
                self.assertEqual(app.session.status, "ready")
                app.page.set("Mood & music")
                app.show_page()
                render()
                panel = app.mood_panel
                click(panel.mood_buttons["tired"])
                self.assertEqual(app.cat.state, "sleep")
                click(panel.milk_button)
                self.assertEqual(app.cat.state, "milk")
                click(panel.mood_buttons["tired"])
                self.assertEqual(app.cat.state, "sleep")
                self.assertFalse(app.cat.canvas.find_withtag("milk"))
                click(panel.mood_buttons["tired"])
                self.assertEqual(app.cat.state, "idle")
                for mood, state in (("happy", "happy"), ("sad", "sad"),
                                    ("stressed", "calm"), ("angry", "angry")):
                    click(panel.mood_buttons[mood])
                    self.assertEqual(app.cat.state, state)
                    click(panel.mood_buttons[mood])
                    self.assertEqual(app.cat.state, "idle")
                click(panel.milk_button)
                self.assertEqual(app.cat.state, "milk")
                click(panel.milk_button)
                self.assertEqual(app.cat.state, "idle")
                click(panel.play_button)
                self.assertTrue(pygame.mixer.music.get_busy())
                click(panel.play_button)
                self.assertFalse(pygame.mixer.music.get_busy())
                app.page.set("Tasks")
                app.show_page()
                render()
                journal = app.journal_panel
                journal.new_task.insert(0, "Reading test")
                click(journal.add_button)
                self.assertIsNotNone(journal.selected_open_task())
                cached_rows = journal.rendered_rows
                journal.title_input.delete(0, "end")
                journal.title_input.insert(0, "Unsaved change")
                app.page.set("Focus")
                app.show_page()
                app.page.set("Tasks")
                app.show_page()
                render()
                self.assertIs(journal.rendered_rows, cached_rows)
                self.assertEqual(journal.title_input.get(), "Unsaved change")
                click(journal.complete_button)
                self.assertEqual(app.journal.summary(1)[2], 1)
                click(journal.undo_button)
                self.assertEqual(app.journal.summary(1)[2], 0)
                selected = journal.selected_task_id()
                journal.title_input.delete(0, "end")
                journal.title_input.insert(0, "\u0643\u0648\u0632 \u0643\u0646\u062a\u0631\u0648\u0644")
                click(journal.details_button)
                self.assertEqual(app.journal.tasks[selected]["title"], "\u0643\u0648\u0632 \u0643\u0646\u062a\u0631\u0648\u0644")
                with patch("journal_panel.messagebox.askyesno", return_value=False):
                    click(journal.delete_button)
                self.assertIn(selected, app.journal.tasks)
                with patch("journal_panel.messagebox.askyesno", return_value=True):
                    click(journal.delete_button)
                self.assertNotIn(selected, StudyJournal(AppSettings()).tasks)
            finally:
                app.close()

    def test_controls_cat_audio_and_saved_preferences(self):
        with tempfile.TemporaryDirectory() as folder, patch.dict(os.environ, {"APPDATA": folder}):
            root = tk.Tk()
            app = App(root)
            try:
                root.after(100, root.quit)
                root.mainloop()
                for mood, state in (("sad", "sad"), ("stressed", "calm"),
                                    ("tired", "sleep"), ("angry", "angry"),
                                    ("happy", "happy")):
                    app.mood_panel.choose_mood(mood)
                    self.assertEqual(app.cat.state, state)
                    self.assertTrue(app.cat.canvas.find_withtag("cat"))
                panel = app.mood_panel
                for choice, expected in (("sleep", "sleep"), ("play", "play"),
                                         ("mix", "sleep")):
                    app.break_buttons[choice].invoke()
                    self.assertEqual(app.cat.state, expected)
                    self.assertEqual(app.break_preview.get(), choice)
                    self.assertEqual(panel.selected_mood.get(), "")
                    if choice == "mix":
                        app.action_started -= 1.6
                        app.update_screen()
                        self.assertEqual(app.cat.state, "play")
                    app.break_buttons[choice].invoke()
                    self.assertEqual(app.break_preview.get(), "")
                    self.assertEqual(app.cat.state, "idle")
                panel.mood_buttons["tired"].invoke()
                self.assertEqual(app.cat.state, "sleep")
                panel.milk_button.invoke()
                self.assertEqual(app.cat.state, "milk")
                self.assertEqual(panel.selected_mood.get(), "milk")
                panel.mood_buttons["tired"].invoke()
                self.assertEqual(app.cat.state, "sleep")
                self.assertFalse(app.cat.canvas.find_withtag("milk"))
                self.assertEqual(panel.selected_mood.get(), "tired")
                panel.mood_buttons["tired"].invoke()
                self.assertEqual(app.cat.state, "idle")
                self.assertEqual(panel.selected_mood.get(), "")
                panel.milk_button.invoke()
                panel.milk_button.invoke()
                self.assertEqual(app.cat.state, "idle")
                self.assertEqual(panel.selected_mood.get(), "")
                app.activity.set("mix")
                app.start_button.invoke()
                self.assertEqual(app.cat.state, "study")
                app.pause_button.invoke()
                self.assertTrue(app.session.paused)
                app.pause_button.invoke()
                app.action_button.invoke()
                self.assertEqual(app.cat.state, "sleep")
                app.action_button.invoke()
                self.assertEqual(app.cat.state, "study")
                app.stop_button.invoke()
                self.assertEqual(app.session.status, "ready")
                sprite = SpriteCat(root, app.cat.canvas, resource("art_template"))
                self.assertTrue(sprite.has_art())
                for state in ("study", "play", "sleep", "happy", "angry", "sad", "calm", "milk"):
                    sprite.set_state(state)
                    self.assertTrue(app.cat.canvas.find_withtag("cat"))
                panel = app.mood_panel
                self.assertIsNotNone(panel.player)
                for index, (title, _) in enumerate(panel.choices):
                    panel.song_box.current(index)
                    panel.play()
                    self.assertTrue(pygame.mixer.music.get_busy(), title)
                    self.assertEqual(panel.current_title, title)
                panel.play_button.invoke()
                self.assertFalse(pygame.mixer.music.get_busy())
                self.assertEqual(panel.play_button.cget("text"), "Play music")
                panel.play_button.invoke()
                self.assertTrue(pygame.mixer.music.get_busy())
                self.assertEqual(panel.play_button.cget("text"), "Stop music")
                self.assertIsNotNone(panel.meow)
                start = SimpleNamespace(x_root=200, y_root=200)
                app.cat_window.start_drag(start)
                app.cat_window.end_drag(start)
                self.assertTrue(panel.meow_channel.get_busy())
                self.assertTrue(pygame.mixer.music.get_busy())
                panel.stop_meow()
                self.assertFalse(panel.meow_channel.get_busy())
                app.cat_window.start_drag(start)
                app.cat_window.end_drag(SimpleNamespace(x_root=215, y_root=210))
                self.assertFalse(panel.meow_channel.get_busy())
                panel.volume.set(40)
                panel.change_volume(40)
                panel.save_volume()
                self.assertAlmostEqual(pygame.mixer.music.get_volume(), 0.4, places=1)
                settings = AppSettings()
                self.assertEqual(settings.get("volume"), 40)
                self.assertEqual(settings.get("favorite_song"), panel.choices[-1][1])
                panel.meow_volume.set(20)
                panel.change_meow_volume(20)
                self.assertAlmostEqual(panel.meow.get_volume(), 0.2, places=1)
                self.assertAlmostEqual(pygame.mixer.music.get_volume(), 0.4, places=1)

                app.journal_panel.new_task.insert(0, "Review OOP")
                app.journal_panel.add_task()
                task_id = app.journal_panel.selected_open_task()
                app.journal_panel.due_input.insert(0, "2026-12-15")
                app.journal_panel.priority_box.set("Urgent")
                app.journal_panel.details_button.invoke()
                self.assertEqual(app.journal.tasks[task_id]["due"], "2026-12-15")
                self.assertEqual(app.journal.tasks[task_id]["priority"], "Urgent")
                app.start_plan()
                self.assertEqual(app.active_task, task_id)
                app.last_tick -= 2
                app.advance_clock()
                self.assertGreaterEqual(app.journal.tasks[task_id]["focus"], 2)
                app.journal_panel.complete_task()
                self.assertEqual(app.cat.state, "happy")
                self.assertEqual(app.journal.summary(1)[2], 1)
                self.assertTrue(app.cat.canvas.find_withtag("celebration"))
                app.journal_panel.undo_task()
                self.assertEqual(app.journal.summary(1)[2], 0)
                self.assertEqual(app.cat.state, "study")
                app.mute_effects.set(True)
                app.save_effects_preference()
                panel.play_meow()
                self.assertFalse(panel.meow_channel.get_busy())
                self.assertTrue(pygame.mixer.music.get_busy())
                self.assertTrue(AppSettings().get("mute_effects"))
                app.cat_name_input.delete(0, "end")
                app.cat_name_input.insert(0, "Lucy")
                app.coat_box.set("Gray")
                app.save_companion()
                self.assertEqual(AppSettings().get("cat_color"), "Gray")
                self.assertEqual(AppSettings().get("cat_name"), "Lucy")
                self.assertEqual(app.pause_menu_label(), "Pause timer")
                app.pause_plan()
                self.assertEqual(app.pause_menu_label(), "Resume timer")
                panel.milk_button.invoke()
                self.assertEqual(app.cat.state, "milk")
                self.assertTrue(app.cat.canvas.find_withtag("milk"))
                app.action_started -= 3.1
                app.celebration_until = 0
                app.update_screen()
                self.assertEqual(app.cat.state, "study")
                self.assertTrue(app.session.paused)
                panel.stop_music()
                self.assertFalse(pygame.mixer.music.get_busy())
            finally:
                app.close()


if __name__ == "__main__":
    unittest.main()
