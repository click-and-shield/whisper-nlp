# Usage:
#   python -u -m unittest -v test_revealer.py


from pathlib import Path
import unittest
import os
import sys


# Set the Python search path...
CURRENT_DIR=os.path.dirname(os.path.abspath(__file__))
SEARCH_PATH=os.path.abspath(os.path.join(CURRENT_DIR, os.path.pardir, 'src'))
sys.path.insert(0, SEARCH_PATH)

sys.stdout.reconfigure(encoding='utf-8')

from whisper.revealer import Revealer, RevealerConfig

class TestRevealer(unittest.TestCase):

    def test_reveal(self):
        haystack_path: Path = Path(os.path.join(CURRENT_DIR, 'data/haystack.txt'))
        messages_path: Path = Path(os.path.join(CURRENT_DIR, 'data/clear-text.txt'))

        config = RevealerConfig(
            language_code='fr',
            length_encoding=16,
            haystack_path=str(haystack_path),
            output_path=str(messages_path),
            secret_key="secret-key",
            overwrite=True,
            verbose=False
        )
        revealer = Revealer(config)
        for sentence in revealer.reveal():
            print(sentence)


if __name__ == '__main__':
    unittest.main()

