"""
Reader module for Whisper.

This module provides utilities for reading sections from a file.
"""

from typing import Tuple, Optional, cast
from typing import Generator
from .types import Char

class Sectionizer:

    def __init__(self) -> None:
        self.section: str = ''
        self.count_nl: int = 0

    def detect(self, character: Optional[Char], last: bool = False) -> Tuple[bool, Optional[str]]:
        if last:
            if self.section == '':
                return False, None
            return True, self.section

        if character == '\n':
            # As long as we encounter a new line, we increment the counter.
            self.count_nl += 1
            return False, None

        if self.count_nl >= 2:
            # If we've encountered more than two new lines, it means that we've reached the end of the current section.
            # Thus, we return the current section and reset the counter.
            self.count_nl = 0
            section: str = self.section
            self.section = cast(str, character)
            return True, section

        if self.count_nl == 1:
            # We've encountered one new line followed by a non-new line character. It means that we are still in the current section.
            self.count_nl = 0
            self.section += ' ' + cast(str, character)
            return False, None

        # We've encountered a non-new line character preceded by no new line.
        # It means that this is the continuation of the current section.
        self.section += cast(str, character)
        return False, None

def read_sections_from_file(path: str) -> Generator[str, None, None]:
    detector = Sectionizer()
    with open(path, 'r', encoding="utf-8") as f:
        while True:
            character: str = f.read(1)
            if character == '': # the end of the file as been reached
                found, section = detector.detect(character=None, last=True)
                if found:
                    yield section
                return
            found, section = detector.detect(character=cast(Char, character))
            if found:
                yield section