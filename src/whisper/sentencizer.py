from typing import Tuple, Generator
import re
import spacy

# See: https://spacy.io/usage/models#languages

LANGUAGES: dict[str, Tuple[str, str, str]] = {
    # "Català":       ("ca", "Catalan"),
    # "中文":          ("zh", "Chinese"),
    # "Hrvatski":     ("hr", "Croatian"),
    # "Dansk":        ("da", "Danish"),
    # "Nederlands":   ("nl", "Dutch"),
    "English":      ("en", "English", "en_core_web_sm"),
    # "Suomi":        ("fi", "Finnish"),
    "Français":     ("fr", "French", "fr_core_news_sm"),
    # "Deutsch":      ("de", "German"),
    # "Ελληνικά":     ("el", "Greek"),
    # "Italiano":     ("it", "Italian"),
    # "日本語":        ("ja", "Japanese"),
    # "한국어":        ("ko", "Korean"),
    # "Lietuvių":     ("lt", "Lithuanian"),
    # "Македонски":   ("mk", "Macedonian"),
    # "Norsk Bokmål": ("nb", "Norwegian Bokmål"),
    # "Polski":       ("pl", "Polish"),
    # "Português":    ("pt", "Portuguese"),
    # "Română":       ("ro", "Romanian"),
    # "Русский":      ("ru", "Russian"),
    # "Slovenščina":  ("sl", "Slovenian"),
    "Español":      ("es", "Spanish", "es_core_news_sm"),
    # "Svenska":      ("sv", "Swedish"),
    # "Українська":   ("uk", "Ukrainian")
}


LANGUAGES_CODES: list[str] = [code for (code, _, _) in LANGUAGES.values()]
LANGUAGES_ENGLISH_NAMES: dict[str, str] = {code: traduction for (code, traduction, _) in LANGUAGES.values()}
LANGUAGES_RAW_NAMES: dict[str, str] = {v[0]: name for (name, v) in LANGUAGES.items()}


class SentencizerError(Exception):
    pass

class Sentencizer:

    @staticmethod
    def get_languages_names() -> list[str]:
        return list(LANGUAGES.keys())

    @staticmethod
    def get_language_code(name: str) -> str:
        name = name.capitalize()
        return LANGUAGES[name][0]

    @staticmethod
    def get_language_english_name(code: str) -> str:
        code = code.lower()
        return LANGUAGES_ENGLISH_NAMES[code]

    @staticmethod
    def get_language_raw_name(code: str) -> str:
        code = code.lower()
        return LANGUAGES_RAW_NAMES[code]

    @staticmethod
    def get_language_package(code: str) -> str:
        code = code.lower()
        return LANGUAGES[LANGUAGES_RAW_NAMES[code]][2]

    @staticmethod
    def check_language(language: str) -> bool:
        return language.lower() in LANGUAGES_CODES

    def __init__(self, language: str = "en", debug: bool = False) -> None:
        self.debug: bool = debug
        language: str = language.lower()
        if not self.check_language(language):
            raise SentencizerError(f'Language "{language}" is not supported.')
        self.language = language
        try:
            self.nlp = spacy.load(Sentencizer.get_language_package(language))
        except Exception as e:
            raise SentencizerError(f'Error while loading language model for "{language}" ("{language}_core_web_sm)" - {e}')

        self.sentences: list[str] = []
        self.doc = None

    def sentencize(self, section: str) -> None:
        section = re.sub(r"((\r?\n)|\s+)+", " ", section)
        self.doc = self.nlp(section)

def read_sentences_from_section(section: str, language: str = "en") -> Generator[str, None, None]:
    sentencizer = Sentencizer(language)
    sentencizer.sentencize(section)
    for sentence in sentencizer.doc.sents:
        yield sentence.text
