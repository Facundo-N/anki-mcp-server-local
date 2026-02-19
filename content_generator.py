import requests
from typing import Dict, Any

class ContentGenerator:
    def __init__(self):
        self.dict_api_url = "https://api.dictionaryapi.dev/api/v2/entries/en/{}"

    def lookup_word(self, word: str) -> Dict[str, Any]:
        """Fetches definition, phonetic, and audio from Free Dictionary API."""
        try:
            response = requests.get(self.dict_api_url.format(word))
            if response.status_code == 200:
                data = response.json()[0]
                
                # Extract key info
                definition = "No definition found."
                example = ""
                audio_url = ""
                phonetic = ""

                # Audio & Phonetic
                for phonetic_data in data.get("phonetics", []):
                    if "audio" in phonetic_data and phonetic_data["audio"]:
                        audio_url = phonetic_data["audio"]
                    if "text" in phonetic_data and phonetic_data["text"]:
                        phonetic = phonetic_data["text"]

                # Definition & Example (get first meaning)
                if data.get("meanings"):
                    first_meaning = data["meanings"][0]
                    if first_meaning.get("definitions"):
                        first_def = first_meaning["definitions"][0]
                        definition = first_def.get("definition", "No definition.")
                        example = first_def.get("example", "")

                return {
                    "word": data.get("word", word),
                    "phonetic": phonetic,
                    "audio": audio_url,
                    "definition": definition,
                    "example": example
                }
            return {"error": "Word not found"}
        except Exception as e:
            return {"error": str(e)}

    def generate_cloze(self, sentence: str, keyword: str = None) -> str:
        """
        Creates a simple cloze deletion card content.
        If keyword is provided, hides that word.
        If not, hides the longest word > 5 chars (heuristic).
        """
        if keyword:
            return sentence.replace(keyword, f"{{{{c1::{keyword}}}}}")
        
        # Simple heuristic: hide longest word
        words = sentence.split()
        longest_word = max(words, key=len)
        if len(longest_word) > 4:
             return sentence.replace(longest_word, f"{{{{c1::{longest_word}}}}}")
        
        return sentence

# Global instance
generator = ContentGenerator()
