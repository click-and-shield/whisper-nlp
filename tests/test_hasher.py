# Usage:
#   python -u -m unittest -v test_hasher.py

from typing import cast
import unittest
import os
import sys

# Set the Python search path...
CURRENT_DIR=os.path.dirname(os.path.abspath(__file__))
SEARCH_PATH=os.path.abspath(os.path.join(CURRENT_DIR, os.path.pardir, 'src'))
sys.path.insert(0, SEARCH_PATH)

from whisper.hasher import Hasher, Byte

class TestHasher(unittest.TestCase):

    def test_hasher(self):
        indexes: list[int] = [1, 20, 300]
        print("")
        for index in indexes:
            algo = Hasher.get_algo_name(cast(Byte, index))
            Hasher.get_parity(algo, "abc", verbose=True)

if __name__ == '__main__':
    unittest.main()
