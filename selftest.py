"""A quick health check for the packaged program.

Run it with:   StudyCat.exe --selftest
No normal window opens. The program checks the things that can break inside
the .exe (a missing file, no sound ...) and writes the result into
selftest.txt in the settings folder (%APPDATA%\\StudyCat).
"""
import os
import tkinter as tk

import pygame

from app_paths import bundle_folder, resource, user_data_folder
from app_settings import AppSettings
from mood_panel import MoodPanel, SONGS


def run_selftest():
    lines = []
    all_ok = True

    def check(name, passed, detail=""):
        nonlocal all_ok
        if not passed:
            all_ok = False
        if passed:
            word = "PASS"
        else:
            word = "FAIL"
        lines.append("%s  %s  %s" % (word, name, detail))

    check("program folder exists", os.path.isdir(bundle_folder()), bundle_folder())
    check("icon file exists", os.path.isfile(resource("icon", "studycat.ico")))
    check("art folder exists", os.path.isdir(resource("art")))
    for title, path in SONGS:
        full = resource("catpal", *path.split("/"))
        check("song file: " + title, os.path.isfile(full))

    root = tk.Tk()
    root.withdraw()
    # a separate settings file, so the real settings are not touched
    settings = AppSettings(os.path.join(user_data_folder(), "selftest_settings.json"))
    panel = MoodPanel(root, settings)

    check("sound device found", panel.player is not None)
    if panel.player is not None:
        panel.choose_mood("sad")
        check("mood answer", "not alone" in panel.reply.cget("text"),
              panel.reply.cget("text"))
        panel.song_box.current(1)
        panel.play()
        root.update()
        check("music is playing", pygame.mixer.music.get_busy(),
              panel.status.cget("text"))
        panel.play_meow()
        check("cat sound is playing",
              panel.meow_channel is not None and panel.meow_channel.get_busy())
        check("music continues during cat sound", pygame.mixer.music.get_busy())
    panel.shutdown()
    root.destroy()

    if all_ok:
        lines.append("ALL CHECKS PASSED")
    else:
        lines.append("SOME CHECKS FAILED")
    report = os.path.join(user_data_folder(), "selftest.txt")
    with open(report, "w") as file:
        file.write("\n".join(lines) + "\n")
