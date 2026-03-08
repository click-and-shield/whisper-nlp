# Usage:
#   python -u -m unittest -v test_whisperer.py
#
# Configuration de PowerShell:
#
#   $env:OPENAI_API_KEY = "..."
#   [Console]::OutputEncoding = [System.Text.Encoding]::UTF8
#   chcp 65001
#
# Configuration de MSDOS:
#
#   set OPENAI_API_KEY=XXXX...XXXX  (no quotes !!!)


from typing import Optional
from pathlib import Path
import unittest
import os
import sys
import tempfile
import re

# Set the Python search path...
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
SEARCH_PATH = os.path.abspath(os.path.join(CURRENT_DIR, os.path.pardir, 'src'))
sys.path.insert(0, SEARCH_PATH)

sys.stdout.reconfigure(encoding='utf-8')

from whisper.database import Sentence
from whisper.whisperer import Whisperer, Database, WhisperConfig, Reformulation
from whisper.message import Message, Vector
from whisper.conversion import Conversion, Byte
from whisper.hasher import Hasher

def set_input_file(path: str, content: str) -> None:
    with open(path, 'w') as f:
        f.write(content)

def strip_margin(text: str) -> str:
    text = re.sub(r"^[\t ]+(.+)$", "\\1", text, flags=re.MULTILINE)
    return text.strip(' \t\n')

OPENAI_API_KEY = os.environ.get('OPENAI_API_KEY')


class TestWhisperer(unittest.TestCase):
    SKIP_TESTS : bool = False
    DATA_DIR: Optional[str] = None
    COVER_TEXT_PATH: Optional[str] = None
    NEEDLE_PATH: Optional[str] = None
    OUTPUT_PATH: Optional[str] = None
    DEBUG_DIR: Optional[str] = None

    @classmethod
    def setUpClass(cls):
        global OPENAI_API_KEY, CURRENT_DIR
        if OPENAI_API_KEY is None:
            print("OPENAI_API_KEY environment variable is not set.")
            print("Unit tests that use ChatGPT will be skipped.")
            TestWhisperer.SKIP_TESTS = True
        TestWhisperer.DATA_DIR = os.path.join(CURRENT_DIR, 'data')
        TestWhisperer.COVER_TEXT_PATH = os.path.join(TestWhisperer.DATA_DIR, 'cover-text.txt')
        TestWhisperer.NEEDLE_PATH = os.path.join(TestWhisperer.DATA_DIR, 'needle.txt')
        TestWhisperer.OUTPUT_PATH = os.path.join(TestWhisperer.DATA_DIR,'haystack.txt')
        TestWhisperer.DEBUG_DIR = os.path.join(CURRENT_DIR, 'debug')

    def test_load_cover_text(self):
        cover_text: str = """
        This is the first sentence.
        This is the second sentence.

        This is the third sentence.
        This is the fourth sentence.        
        """

        needle_path = os.path.join(tempfile.gettempdir(), 'needle.txt') # not used but must exist
        set_input_file(needle_path, 'not used')

        input_path = os.path.join(tempfile.gettempdir(), 'needle.txt')
        cover_text = strip_margin(cover_text)
        set_input_file(input_path, cover_text)

        try:
            # Instantiate a Whisperer object.
            config = WhisperConfig(language_code='en',
                                   length_encoding=16,
                                   covertext_path=input_path,
                                   needle_path=needle_path,
                                   output_path='not used',
                                   secret_key='not used',
                                   context_length=3,
                                   chat_gpt_api_key=OPENAI_API_KEY,
                                   debug_dir=None,
                                   overwrite=True)
            whisperer = Whisperer(config=config)

            for _ in whisperer.load_cover_text(): pass
            db = whisperer.db

            self.assertEqual(db.get_number_of_sections(), 2)
            self.assertEqual(db.get_number_of_sentences(), 4)
            sentences: list[Sentence] = list(db.get_sentences())
            self.assertEqual(sentences[0].original_text, "This is the first sentence.")
            self.assertEqual(sentences[1].original_text, "This is the second sentence.")
            self.assertEqual(sentences[2].original_text, "This is the third sentence.")
            self.assertEqual(sentences[3].original_text, "This is the fourth sentence.")

            self.assertEqual(sentences[0].section.absolute_index, 0)
            self.assertEqual(sentences[1].section.absolute_index, 0)
            self.assertEqual(sentences[2].section.absolute_index, 1)
            self.assertEqual(sentences[3].section.absolute_index, 1)

            self.assertEqual(sentences[0].absolute_index, 0)
            self.assertEqual(sentences[1].absolute_index, 1)
            self.assertEqual(sentences[2].absolute_index, 2)
            self.assertEqual(sentences[3].absolute_index, 3)

            self.assertEqual(sentences[0].relative_index, 0)
            self.assertEqual(sentences[1].relative_index, 1)
            self.assertEqual(sentences[2].relative_index, 0)
            self.assertEqual(sentences[3].relative_index, 1)

            whisperer.destroy()
        finally:
            if os.path.exists(input_path):
                os.remove(input_path)
            if os.path.exists(needle_path):
                os.remove(needle_path)

    def test_init_database(self):

        cover_text_path: str = os.path.join(tempfile.gettempdir(), 'cover-text.txt')
        needle_path: str = os.path.join(tempfile.gettempdir(), 'needle.txt')
        length_encoding: int = 16

        try:
            # Generate a cover text with 10 sections, each with 3 sentences.
            section_count: int = 30
            sentence_per_section_count: int = 3
            count: int = 0
            sections: list[str] = []
            for section_idx in range(section_count):
                sentences: list[str] = []
                for sentence_idx in range(sentence_per_section_count):
                    sentences.append(f"This is the sentence number {count}.")
                    count += 1
                sections.append("\n".join(sentences))
            cover_text: str = "\n\n".join(sections)
            set_input_file(cover_text_path, cover_text)

            # Generate a needle.
            needle: str = "abc"
            set_input_file(needle_path, needle)
            needle_vector: Vector = Message.string_to_vector(needle, length_encoding)

            # Instantiate a Whisperer object.
            config = WhisperConfig(language_code='en',
                                   length_encoding=length_encoding,
                                   covertext_path=cover_text_path,
                                   needle_path=needle_path,
                                   output_path='not used',
                                   secret_key="secret key",
                                   context_length=3,
                                   chat_gpt_api_key=OPENAI_API_KEY,
                                   debug_dir=None,
                                   overwrite=True)
            whisperer = Whisperer(config=config)

            # Load the cover text and check that the number of sections and sentences is correct.
            for _ in whisperer.init_database(): pass
            db = whisperer.db
            secret_key_bytes: list[Byte] = whisperer.key

            # Check the result.
            self.assertEqual(db.get_number_of_sections(), section_count)
            self.assertEqual(db.get_number_of_sentences(), section_count * sentence_per_section_count)

            for i in range(len(needle_vector)):
                expected_hash: str = Hasher.get_algo_name(secret_key_bytes[i])
                sentence: Sentence = db.get_sentence_by_absolute_index(i)
                self.assertEqual(sentence.expected_bit, needle_vector[i])
                self.assertIsNone(sentence.reformulation)
                self.assertEqual(sentence.hash, expected_hash, "Invalid hash for sentence %d: %s" % (i, sentence.hash))

            for i in range(len(needle_vector), db.get_number_of_sentences()):
                self.assertIsNone(db.get_sentence_by_absolute_index(i).expected_bit)
                self.assertIsNone(db.get_sentence_by_absolute_index(i).hash)
                self.assertEqual(db.get_sentence_by_absolute_index(i).need_reformulation, 0)
                self.assertIsNone(db.get_sentence_by_absolute_index(i).reformulation)
            whisperer.destroy()
        finally:
            if os.path.exists(cover_text_path):
                os.remove(cover_text_path)
            if os.path.exists(needle_path):
                os.remove(needle_path)

    def test_whisper(self):
        global OPENAI_API_KEY
        if TestWhisperer.SKIP_TESTS:
            print("Skipping test_whisper because OPENAI_API_KEY is not set.")
            return

        # Instantiate a Whisperer object.
        config = WhisperConfig(language_code='fr',
                               length_encoding=16,
                               covertext_path=TestWhisperer.COVER_TEXT_PATH,
                               needle_path=TestWhisperer.NEEDLE_PATH,
                               output_path=TestWhisperer.OUTPUT_PATH,
                               secret_key="secret key",
                               context_length=3,
                               chat_gpt_api_key=OPENAI_API_KEY,
                               debug_dir=TestWhisperer.DEBUG_DIR,
                               overwrite=True)
        whisperer = Whisperer(config=config)

        for _ in whisperer.init(): pass
        for reformulation in whisperer.whisper_with_openai_api_token():
            print(f'Original: {reformulation.original_text}\n   -> {reformulation.reformulation}')
        whisperer.destroy()


if __name__ == '__main__':
    unittest.main()


