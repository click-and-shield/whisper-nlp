# Usage:
#    python -m unittest -v test_sentencizer.py

import unittest
import os
import sys
import re

# Set the Python search path...
CURRENT_DIR=os.path.dirname(os.path.abspath(__file__))
SEARCH_PATH=os.path.abspath(os.path.join(CURRENT_DIR, os.path.pardir, 'src'))
sys.path.insert(0, SEARCH_PATH)

from whisper import sentencizer
from whisper.sentencizer import Sentencizer

class TestSentencizer(unittest.TestCase):

    def test_read_sentences_from_section_1(self):
        section: str = """
        When on board H.M.S. ‘Beagle,’ as naturalist, I was much struck with certain facts in the distribution of the 
        inhabitants of South America, and in the geological relations of the present to the past inhabitants of that
        continent. 
        These facts seemed to me to throw some light on the origin of species—that mystery of mysteries,
        as it has been called by one of our greatest philosophers. On my return home, it occurred to me, in 1837, 
        that something might perhaps be made out on this question by patiently accumulating and reflecting on all 
        sorts of facts which could possibly have any bearing on it. After five years’ work I allowed myself to speculate 
        on the subject, and drew up some short notes; these I enlarged in 1844 into a sketch of the conclusions, which 
        then seemed to me probable: from that period to the present day I have steadily pursued the same object. I hope 
        that I may be excused for entering on these personal details, as I give them to show that I have not been hasty 
        in coming to a decision.
        """

        expected_sentences: list[str] = [
            "When on board H.M.S. ‘Beagle,’ as naturalist, I was much struck with certain facts in the distribution of the inhabitants of South America, and in the geological relations of the present to the past inhabitants of that continent.",
            "These facts seemed to me to throw some light on the origin of species—that mystery of mysteries, as it has been called by one of our greatest philosophers.",
            "On my return home, it occurred to me, in 1837, that something might perhaps be made out on this question by patiently accumulating and reflecting on all sorts of facts which could possibly have any bearing on it.",
            "After five years’ work I allowed myself to speculate on the subject, and drew up some short notes; these I enlarged in 1844 into a sketch of the conclusions, which then seemed to me probable: from that period to the present day I have steadily pursued the same object.",
            "I hope that I may be excused for entering on these personal details, as I give them to show that I have not been hasty in coming to a decision."
        ]

        sentences: list[str] = []
        section = re.sub(r"^\s+", "", section)
        section = re.sub(r"((\r?\n)|\s+)+", " ", section, flags=re.MULTILINE)

        for sentence in sentencizer.read_sentences_from_section(section, language="en"):
            sentences.append(sentence)
        self.assertEqual(len(sentences), len(expected_sentences))
        for i in range(len(sentences)):
            self.assertEqual(sentences[i], expected_sentences[i])

    def test_read_sentences_from_section_2(self):
        section: str = """
        Le roman 1984 commence par une atmosphère pesante et oppressante, dans laquelle chaque détail du quotidien semble chargé d’un malaise latent.
        L’ouverture sur une ville grise et froide installe immédiatement une impression de stagnation et de désolation, où le monde est à la fois familier et profondément inquiétant.
        Chaque élément du décor contribue à rendre palpable la mainmise du pouvoir sur le quotidien.
        
        Le lecteur découvre très vite que le temps lui-même est suspect.
        Les horloges qui sonnent treize heures ou l’indication d’événements quotidiens perturbés donnent le sentiment que la réalité a été modifiée, que les conventions et les repères élémentaires ne sont plus fiables. 
        Ce décalage subtil prépare le terrain à l’angoisse et à l’incertitude qui imprègnent tout le récit.
        """

        expected_sentences: list[str] = [
        "Le roman 1984 commence par une atmosphère pesante et oppressante, dans laquelle chaque détail du quotidien semble chargé d’un malaise latent.",
        "L’ouverture sur une ville grise et froide installe immédiatement une impression de stagnation et de désolation, où le monde est à la fois familier et profondément inquiétant.",
        "Chaque élément du décor contribue à rendre palpable la mainmise du pouvoir sur le quotidien.",
        "Le lecteur découvre très vite que le temps lui-même est suspect.",
        "Les horloges qui sonnent treize heures ou l’indication d’événements quotidiens perturbés donnent le sentiment que la réalité a été modifiée, que les conventions et les repères élémentaires ne sont plus fiables.",
        "Ce décalage subtil prépare le terrain à l’angoisse et à l’incertitude qui imprègnent tout le récit."
        ]

        sentences: list[str] = []
        section = re.sub(r"^\s+", "", section)
        section = re.sub(r"((\r?\n)|\s+)+", " ", section, flags=re.MULTILINE)

        for sentence in sentencizer.read_sentences_from_section(section, language="fr"):
            sentences.append(sentence)
        self.assertEqual(len(sentences), len(expected_sentences))
        for i in range(len(sentences)):
            self.assertEqual(sentences[i], expected_sentences[i])

    def test_get_language_code(self):
        self.assertEqual(Sentencizer.get_language_code("English"), "en")
        self.assertEqual(Sentencizer.get_language_code("Français"), "fr")

    def test_get_language_english_name(self):
        self.assertEqual(Sentencizer.get_language_english_name("en"), "English")
        self.assertEqual(Sentencizer.get_language_english_name("fr"), "French")

    def test_get_language_raw_name(self):
        self.assertEqual(Sentencizer.get_language_raw_name("en"), "English")
        self.assertEqual(Sentencizer.get_language_raw_name("fr"), "Français")

    def test_get_language_package(self):
        self.assertEqual(Sentencizer.get_language_package("en"), "en_core_web_sm")
        self.assertEqual(Sentencizer.get_language_package("fr"), "fr_core_news_sm")

if __name__ == '__main__':
    unittest.main()
