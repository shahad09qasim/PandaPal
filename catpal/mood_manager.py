class MoodManager:
    def __init__(self):
        self.__mood = "neutral"
    def set_mood(self, mood):
        if mood in ["happy", "sad", "stressed", "tired", "angry"]:
            self.__mood = mood
        else:
            raise ValueError("Invalid mood")
    def get_mood(self):
        return self.__mood
    def get_response(self):
        if self.__mood == "happy":
            return "Yay! Let's enjoy this beautiful day!"
        elif self.__mood == "angry":
            return "Meow! Want to talk about it?"
        elif self.__mood == "sad":
            return "I'm here for you. You're not alone."

        elif self.__mood == "stressed":
            return "Take a deep breath. You can do it!"

        elif self.__mood == "tired":
            return "You deserve a little rest."

        else:
            return "Meow! How are you feeling today?"

    def suggest_music(self):
        return self.__mood in ["sad", "stressed", "tired", "angry"]