from googletrans import Translator

class LanguageManager:
    def __init__(self):
        self.translator = Translator()
        self.target_language = "en"

    def select_language(self, selected_language):
        if selected_language == "English":
            self.target_language = "en"
        elif selected_language == "Spanish":
            self.target_language = "es"
        elif selected_language == "French":
            self.target_language = "fr"
        elif selected_language == "Urdu":
            self.target_language = "ur"

    def translate_text(self, text):
        translation = self.translator.translate(text, dest=self.target_language)
        return translation.text
