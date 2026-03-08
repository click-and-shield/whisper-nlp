from typing import Optional, Generator
import os
import sqlite3
from pathlib import Path
from dataclasses import dataclass
from .randtools import RandTools
from .types import Bit

@dataclass
class Section:
    id: int
    """The (database) ID of the section."""
    absolute_index: int
    """The position of the section in the original text (starting from 0)."""
    original_text: str
    """The original section."""

@dataclass
class Sentence:
    id: int
    """The (database) ID of the sentence."""
    absolute_index: int
    """The position of the sentence in the original text (starting from 0)."""
    section: Section
    """The section the sentence belongs to."""
    relative_index: int
    """The position of the sentence in its section (starting from 0)."""
    original_text: str
    """The original sentence."""
    expected_bit: Optional[Bit] = None
    """The expected bit of the sentence."""
    hash: Optional[str] = None
    """The name of the hashing function to be used."""
    need_reformulation: bool = False
    """Whether a reformulation is needed for the sentence."""
    reformulation: Optional[str] = None
    """The reformulation of the sentence."""

class DatabaseError(Exception):
    pass

class Database:

    def __init__(self, db_path: Optional[str] = None, init: bool = True):
        if db_path is None:
            db_path = 'file-db-' + RandTools.random_string(10) + '.sqlite'
        self.db_file_path: Path = Path(db_path)
        self.db = sqlite3.connect(db_path)
        if init:
            cursor = self.db.cursor()
            try:
                cursor.execute("""CREATE TABLE IF NOT EXISTS section (
                                     "id" INTEGER PRIMARY KEY,
                                     "absolute_index" INTEGER NOT NULL,
                                     "original_text" TEXT NOT NULL)
                               """)

                cursor.execute("""CREATE TABLE IF NOT EXISTS sentence (
                                     "id" INTEGER PRIMARY KEY,
                                     "section_id" INTEGER NOT NULL,
                                     "absolute_index" INTEGER NOT NULL,
                                     "relative_index" INTEGER NOT NULL,
                                     "original_text" TEXT NOT NULL,
                                     "expected_bit" integer DEFAULT NULL,
                                     "hash" TEXT DEFAULT NULL,
                                     "need_reformulation" integer DEFAULT 0,
                                     "reformulation" TEXT DEFAULT NULL,
                                     FOREIGN KEY(section_id) REFERENCES section(id))
                               """)

                cursor.execute("CREATE INDEX IF NOT EXISTS idx_sentence_section_id ON sentence(section_id)")
                cursor.execute("CREATE UNIQUE INDEX IF NOT EXISTS idx_sentence_absolute_index ON sentence(absolute_index)")
                cursor.execute("CREATE UNIQUE INDEX IF NOT EXISTS idx_sentence_index ON sentence(absolute_index, relative_index)")
                cursor.execute("CREATE UNIQUE INDEX IF NOT EXISTS idx_section_absolute_index ON section(absolute_index)")
            finally:
                cursor.close()
        self.db.commit()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.destroy()

    def close(self) -> None:
        self.db.close()
        self.db = None

    def destroy(self) -> None:
        if not self.db_file_path.exists():
            return
        self.close()
        try:
            os.remove(self.db_file_path)
        except PermissionError:
            print("Unable to remove file: " + str(self.db_file_path), flush=True)

    def add_section(self, absolute_index: int, original_text: str) -> int:
        """Adds a section to the database. Returns the (database) ID of the new section."""
        cursor = self.db.cursor()
        try:
            cursor.execute("INSERT INTO section (absolute_index, original_text) VALUES (?, ?)", (absolute_index, original_text))
            new_id: int = cursor.lastrowid
            self.db.commit()
            return new_id
        finally:
            cursor.close()

    def add_sentence(self, section_id: int, absolute_index: int, relative_index: int, original_text: str) -> int:
        """Adds a sentence to the database. Returns the (database) ID of the new sentence."""
        cursor = self.db.cursor()
        try:
            cursor.execute("INSERT INTO sentence (section_id, absolute_index, relative_index, original_text) VALUES (?, ?, ?, ?)", (section_id, absolute_index, relative_index, original_text))
            new_id: int = cursor.lastrowid
            self.db.commit()
            return new_id
        finally:
            cursor.close()

    def set_sentence_constraint(self, sentence_id: int, expected_bit: Bit, hash: str, need_reformulation: bool) -> None:
        cursor = self.db.cursor()
        try:
            cursor.execute("UPDATE sentence SET expected_bit=?, hash=?, need_reformulation=? WHERE id=?", (expected_bit, hash, 1 if need_reformulation else 0, sentence_id, ))
            self.db.commit()
        finally:
            cursor.close()

    def set_sentence_reformulation(self, sentence_id: int, reformulation: str) -> None:
        cursor = self.db.cursor()
        try:
            cursor.execute("UPDATE sentence SET reformulation=? WHERE id=?", (reformulation, sentence_id, ))
            self.db.commit()
            n = cursor.execute("SELECT Changes()").fetchone()[0]
            if n == 0:
                raise DatabaseError("Invalid sentence ID: {}".format(sentence_id))
        finally:
            cursor.close()

    def get_section_by_id(self, section_id: int) -> Section:
        cursor = self.db.cursor()
        try:
            row = cursor.execute('SELECT "id", "absolute_index", "original_text" FROM section WHERE id=?', (section_id, )).fetchone()
            if row is None:
                raise DatabaseError("Invalid section ID: {}".format(section_id))
        finally:
            cursor.close()
        return Section(id=row[0], absolute_index=row[1], original_text=row[2])

    def get_section_by_absolute_index(self, absolute_index: int) -> Section:
        cursor = self.db.cursor()
        try:
            row = cursor.execute('SELECT "id", "absolute_index", "original_text" FROM section WHERE absolute_index=?', (absolute_index, )).fetchone()
            if row is None:
                raise DatabaseError("Invalid section absolute: {}".format(absolute_index))
        finally:
            cursor.close()
        return Section(id=row[0], absolute_index=row[1], original_text=row[2])

    def get_sentence_by_id(self, sentence_id: int) -> Sentence:
        cursor = self.db.cursor()
        try:
            row = cursor.execute('SELECT "id", "section_id", "absolute_index", "relative_index", "original_text", "expected_bit", "hash", "need_reformulation", "reformulation" FROM sentence WHERE id=?', (sentence_id, )).fetchone()
            if row is None:
                raise DatabaseError("Invalid sentence ID: {}".format(sentence_id))
        finally:
            cursor.close()
        return Sentence(id=row[0], section=self.get_section_by_id(row[1]), absolute_index=row[2], relative_index=row[3], original_text=row[4], expected_bit=row[5], hash=row[6], need_reformulation=row[7] == 1, reformulation=row[8])

    def get_number_of_sections(self):
        cursor = self.db.cursor()
        try:
            return cursor.execute('SELECT COUNT(*) FROM section').fetchone()[0]
        finally:
            cursor.close()

    def get_sentence_by_absolute_index(self, absolute_index: int) -> Sentence:
        cursor = self.db.cursor()
        try:
            row = cursor.execute('SELECT "id", "section_id", "absolute_index", "relative_index", "original_text", "expected_bit", "hash", "need_reformulation", "reformulation" FROM sentence WHERE absolute_index=?', (absolute_index, )).fetchone()
            if row is None:
                raise DatabaseError("Invalid sentence absolute index: {}".format(absolute_index))
        finally:
            cursor.close()
        return Sentence(id=row[0], section=self.get_section_by_id(row[1]), absolute_index=row[2], relative_index=row[3], original_text=row[4], expected_bit=row[5], hash=row[6], need_reformulation=row[7] == 1, reformulation=row[8])

    def get_number_of_sentences(self):
        cursor = self.db.cursor()
        try:
            return cursor.execute('SELECT COUNT(*) FROM sentence').fetchone()[0]
        finally:
            cursor.close()

    def get_sections(self) -> Generator[Section, None, None]:
        cursor = self.db.cursor()
        try:
            for row in cursor.execute('SELECT "id", "absolute_index", "original_text" FROM section ORDER BY "absolute_index"'):
                yield Section(id=row[0], absolute_index=row[1], original_text=row[2])
        finally:
            cursor.close()

    def get_sentences(self) -> Generator[Sentence, None, None]:
        cursor = self.db.cursor()
        try:
            for row in cursor.execute('SELECT "id", "section_id", "absolute_index", "relative_index", "original_text", "expected_bit", "hash", "need_reformulation", "reformulation" FROM sentence ORDER BY "section_id", "absolute_index", "relative_index"'):
                yield Sentence(id=row[0], section=self.get_section_by_id(row[1]), absolute_index=row[2], relative_index=row[3], original_text=row[4], expected_bit=row[5], hash=row[6], need_reformulation=row[7] == 1, reformulation=row[8])
        finally:
            cursor.close()

    def get_sentences_to_reformulate(self) -> Generator[Sentence, None, None]:
        cursor = self.db.cursor()
        try:
            for row in cursor.execute('SELECT "id", "section_id", "absolute_index", "relative_index", "original_text", "expected_bit", "hash", "need_reformulation", "reformulation" FROM sentence WHERE "need_reformulation"=1 ORDER BY "section_id", "absolute_index", "relative_index" '):
                yield Sentence(id=row[0], section=self.get_section_by_id(row[1]), absolute_index=row[2], relative_index=row[3], original_text=row[4], expected_bit=row[5], hash=row[6], need_reformulation=row[7] == 1, reformulation=row[8])
        finally:
            cursor.close()

    def get_sentences_already_valid(self) -> Generator[Sentence, None, None]:
        cursor = self.db.cursor()
        try:
            for row in cursor.execute('SELECT "id", "section_id", "absolute_index", "relative_index", "original_text", "expected_bit", "hash", "need_reformulation", "reformulation" FROM sentence WHERE "need_reformulation"=0 ORDER BY "section_id", "absolute_index", "relative_index" '):
                yield Sentence(id=row[0], section=self.get_section_by_id(row[1]), absolute_index=row[2], relative_index=row[3], original_text=row[4], expected_bit=row[5], hash=row[6], need_reformulation=row[7] == 1, reformulation=row[8])
        finally:
            cursor.close()

    def get_previous_sentences(self, sentence: Sentence, max_count: int) -> list[Sentence]:
        cursor = self.db.cursor()
        try:
            result: list[Sentence] = []
            rows = cursor.execute('SELECT "id", "section_id", "absolute_index", "relative_index", "original_text", "expected_bit", "hash", "need_reformulation", "reformulation" FROM sentence WHERE "absolute_index"<? ORDER BY "absolute_index" DESC LIMIT ?', (sentence.absolute_index, max_count)).fetchall()
            for row in rows:
                result.append(Sentence(id=row[0], section=self.get_section_by_id(row[1]), absolute_index=row[2], relative_index=row[3], original_text=row[4], expected_bit=row[5], hash=row[6], need_reformulation=row[7] == 1, reformulation=row[8]))
            result.reverse()
            return result
        finally:
            cursor.close()

    def get_next_sentences(self, sentence: Sentence, max_count: int) -> list[Sentence]:
        cursor = self.db.cursor()
        try:
            result: list[Sentence] = []
            rows = cursor.execute('SELECT "id", "section_id", "absolute_index", "relative_index", "original_text", "expected_bit", "hash", "need_reformulation", "reformulation" FROM sentence WHERE "absolute_index">? ORDER BY "absolute_index" LIMIT ?', (sentence.absolute_index, max_count)).fetchall()
            for row in rows:
                result.append(Sentence(id=row[0], section=self.get_section_by_id(row[1]), absolute_index=row[2], relative_index=row[3], original_text=row[4], expected_bit=row[5], hash=row[6], need_reformulation=row[7] == 1, reformulation=row[8]))
            return result
        finally:
            cursor.close()

    def get_sentences_by_section_id(self, section_id: int) -> list[Sentence]:
        cursor = self.db.cursor()
        try:
            result: list[Sentence] = []
            rows = cursor.execute('SELECT "id", "section_id", "absolute_index", "relative_index", "original_text", "expected_bit", "hash", "need_reformulation", "reformulation" FROM sentence WHERE "section_id"=? ORDER BY "absolute_index"',(section_id, )).fetchall()
            for row in rows:
                result.append(Sentence(id=row[0], section=self.get_section_by_id(row[1]), absolute_index=row[2], relative_index=row[3], original_text=row[4], expected_bit=row[5], hash=row[6], need_reformulation=row[7] == 1, reformulation=row[8]))
            return result
        finally:
            cursor.close()
