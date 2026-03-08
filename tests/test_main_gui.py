# Usage:
#   python -u -m unittest -v test_main_gui.py

import unittest
import os
import sys

# Set the Python search path...
CURRENT_DIR=os.path.dirname(os.path.abspath(__file__))
SEARCH_PATH=os.path.abspath(os.path.join(CURRENT_DIR, os.path.pardir, 'src'))
sys.path.insert(0, SEARCH_PATH)

from whisper.main_gui import MainGui

class TestMainGui(unittest.TestCase):

    def test_main_gui(self):
        gui = MainGui()
        gui.root.mainloop()

if __name__ == '__main__':
    unittest.main()
