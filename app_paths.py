"""Helps the program find its files.

The program can run in two ways:
  1. from source:   py main.py
  2. as the .exe:   StudyCat.exe  (made with PyInstaller)

Inside the .exe our files are not in the normal folder anymore. PyInstaller
unpacks them into a temporary folder every time the .exe starts. The functions
below hide this difference, so the other files do not need to care.
"""
import os
import sys


def is_frozen():
    """True when we run inside the .exe, False when we run from source."""
    return getattr(sys, "frozen", False)


def bundle_folder():
    """The folder that holds our program files (pictures, music, icon ...)."""
    if is_frozen():
        return sys._MEIPASS      # the temporary folder PyInstaller made
    return os.path.dirname(os.path.abspath(__file__))


def exe_folder():
    """The folder where StudyCat.exe (or main.py) lies."""
    if is_frozen():
        return os.path.dirname(sys.executable)
    return os.path.dirname(os.path.abspath(__file__))


def resource(*parts):
    """Full path of a file that is shipped with the program.

    Example: resource("icon", "studycat.ico")
    """
    return os.path.join(bundle_folder(), *parts)


def user_data_folder():
    """A folder in the user's profile for settings and the error log.

    We cannot save settings next to the .exe, because the program files
    are temporary. This folder stays between runs.
    """
    base = os.environ.get("APPDATA") or os.path.expanduser("~")
    folder = os.path.join(base, "StudyCat")
    os.makedirs(folder, exist_ok=True)
    return folder


def find_art_folder():
    """Where the cat drawings (PNG files) are.

    An "art" folder next to StudyCat.exe wins. So the artist can test new
    drawings without building the .exe again.
    """
    next_to_exe = os.path.join(exe_folder(), "art")
    if os.path.isfile(os.path.join(next_to_exe, "idle_1.png")):
        return next_to_exe
    return resource("art")
