# Usage:
#   python -u -m unittest -v test_sectionizer.py

import unittest
import os
import sys
import tempfile

# Set the Python search path...
CURRENT_DIR=os.path.dirname(os.path.abspath(__file__))
SEARCH_PATH=os.path.abspath(os.path.join(CURRENT_DIR, os.path.pardir, 'src'))
INPUT_PATH: str = os.path.join(tempfile.gettempdir(), 'needle.txt')
sys.path.insert(0, SEARCH_PATH)

from whisper import sectionizer


def set_input_file(path: str, content: str) -> None:
    with open(path, 'w') as f:
        f.write(content)

class TestSectionizer(unittest.TestCase):

    def test_read_sections_from_file_1(self):
        inputs = ['Sentence1 is first.\nAnd a second sentence.',
                  '',
                  '',
                  'Is sentence2 second ?',
                  '',
                  'Sentence3 is next ...',
                  '',
                  "Test's is processed.",
                  '',
                  '',
                  '',
                  'This is a unit-test.',
                  '']
        try:
            set_input_file(INPUT_PATH, "\n".join(inputs))
            print('\n%s\n' % "\n".join(inputs))
            sections: list[str] = []
            for section in sectionizer.read_sections_from_file(INPUT_PATH):
                sections.append(section)
            print('\n%s\n' % sections)
            self.assertEqual(len(sections), 5)
            self.assertEqual(sections[0], "Sentence1 is first. And a second sentence.")
            self.assertEqual(sections[1], "Is sentence2 second ?")
            self.assertEqual(sections[2], "Sentence3 is next ...")
            self.assertEqual(sections[3], "Test's is processed.")
            self.assertEqual(sections[4], "This is a unit-test.")
        finally:
            if os.path.exists(INPUT_PATH):
                os.remove(INPUT_PATH)

if __name__ == '__main__':
    unittest.main()
