from mood_manager import MoodManager
from music_player import MusicPlayer
import tkinter as tk
from tkinter import filedialog
def choose_music():
    root = tk.Tk()
    root.withdraw()

    song = filedialog.askopenfilename(
        title="Choose your favorite music",
        filetypes=[("MP3 Files", "*.mp3")]
    )

    root.destroy()
    return song

def select_music():

    songs = {
        "1": "assets/music/calm_piano.mp3",
        "2": "assets/music/lofi_study.mp3",
        "3": "assets/music/happy_acoustic.mp3",
        "4": "assets/music/relaxing_ambient.mp3"
    }

    print("\nChoose your music:")
    print("1. Calm Piano")
    print("2. Lo-fi Study")
    print("3. Happy Acoustic")
    print("4. Relaxing Ambient")
    print("5. Choose my own music")

    choice = input("Enter your choice (1-5): ")

    if choice == "5":
        return choose_music()

    return songs.get(choice)

cat = MoodManager()

while True:
    print("Choose: happy, sad, stressed, tired, angry")

    mood = input("Meow! How are you feeling today? ").strip().lower()

    try:
        cat.set_mood(mood)
        break

    except ValueError:
        print("Meow! Please choose a valid mood.")

print(cat.get_response())

if cat.suggest_music():

    answer = input("Would you like to listen to music? (yes/no): ")

    if answer.strip().lower() == "yes":
        player = MusicPlayer()

        song = player.get_favorite_song()

        if song:
            change = input("Change your favorite music? (yes/no): ")

            if change.strip().lower() == "yes":
                new_song = select_music()

                if new_song:
                    song = new_song
        else:

            song = select_music()

        if song:
            player.set_favorite_song(song)
            player.play()

            input("Press Enter to stop the music...")
            player.stop()
        else:
            print("No music selected.")

    else:
        print("Okay! I'm here if you need me.")