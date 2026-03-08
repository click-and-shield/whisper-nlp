# Usage:
#   python -u -m unittest -v test_database.py

from typing import cast
import unittest
import os
import sys

# Set the Python search path...
CURRENT_DIR=os.path.dirname(os.path.abspath(__file__))
SEARCH_PATH=os.path.abspath(os.path.join(CURRENT_DIR, os.path.pardir, 'src'))
sys.path.insert(0, SEARCH_PATH)

from whisper.database import Database, Section, Sentence, Bit

class TestDatabase(unittest.TestCase):

    def test_add_section(self):
        db = Database()
        try:
            db.add_section(0, 'Section 1')
        finally:
            db.destroy()

    def test_get_section_by_id(self):
        db = Database()
        try:
            section_id = db.add_section(0, 'Section 1')
            section: Section = db.get_section_by_id(section_id)
            self.assertEqual(section.absolute_index, 0)
            self.assertEqual(section.original_text, 'Section 1')
        finally:
            db.destroy()

    def test_get_section_by_absolute_index(self):
        db = Database()
        try:
            section_id = db.add_section(10, 'Section 1')
            section: Section = db.get_section_by_absolute_index(10)
            self.assertEqual(section.absolute_index, 10)
            self.assertEqual(section.original_text, 'Section 1')
            sid: Section = db.get_section_by_id(section_id)
            self.assertEqual(sid.absolute_index, 10)
            self.assertEqual(sid.original_text, 'Section 1')
        finally:
            db.destroy()

    def test_add_sentence(self):
        db = Database()
        try:
            section_id = db.add_section(0, 'Section 1')
            db.add_sentence(section_id, 0, 0, 'Sentence 1')
        finally:
            db.destroy()

    def test_set_sentence_constraint(self):
        db = Database()
        try:
            section_id = db.add_section(0, 'Section 1')
            sentence_id = db.add_sentence(section_id, 0, 1, 'Sentence 1')
            db.set_sentence_constraint(sentence_id, cast(Bit, 0), 'md5', True)
        finally:
            db.destroy()

    def test_set_sentence_reformulation(self):
        db = Database()
        try:
            section_id = db.add_section(0, 'Section 1')
            sentence_id = db.add_sentence(section_id, 0, 1, 'Sentence 1')
            db.set_sentence_reformulation(sentence_id, 'Reformulation')
        finally:
            db.destroy()

    def test_get_sentence_by_id_1(self):
        db = Database()
        try:
            section_id = db.add_section(0, 'Section 1')
            sentence_id = db.add_sentence(section_id, 0, 1, 'Sentence 1')
            sentence: Sentence = db.get_sentence_by_id(sentence_id)
            self.assertEqual(sentence.absolute_index, 0)
            self.assertEqual(sentence.relative_index, 1)
            self.assertEqual(sentence.original_text, 'Sentence 1')
            self.assertEqual(sentence.expected_bit, None)
            self.assertEqual(sentence.hash, None)
            self.assertEqual(sentence.need_reformulation, False)
            self.assertEqual(sentence.reformulation, None)
            self.assertEqual(sentence.section.absolute_index, 0)
            self.assertEqual(sentence.section.original_text, 'Section 1')
        finally:
            db.destroy()

    def test_get_sentence_by_id_2(self):
        db = Database()
        try:
            section_id = db.add_section(0, 'Section 1')
            sentence_id = db.add_sentence(section_id, 0, 1, 'Sentence 1')
            db.set_sentence_constraint(sentence_id, cast(Bit, 1), 'md5', True)
            db.set_sentence_reformulation(sentence_id, 'Reformulation')
            sentence: Sentence = db.get_sentence_by_id(sentence_id)
            self.assertEqual(sentence.absolute_index, 0)
            self.assertEqual(sentence.relative_index, 1)
            self.assertEqual(sentence.original_text, 'Sentence 1')
            self.assertEqual(sentence.expected_bit, 1)
            self.assertEqual(sentence.hash, 'md5')
            self.assertEqual(sentence.need_reformulation, True)
            self.assertEqual(sentence.reformulation, 'Reformulation')
            self.assertEqual(sentence.section.absolute_index, 0)
            self.assertEqual(sentence.section.original_text, 'Section 1')
        finally:
            db.destroy()

    def test_get_sentence_by_absolute_index(self):
        db = Database()
        try:
            section_id = db.add_section(0, 'Section 1')
            sentence_id = db.add_sentence(section_id, 10, 1, 'Sentence 1')
            sentence: Sentence = db.get_sentence_by_absolute_index(10)
            self.assertEqual(sentence.absolute_index, 10)
            self.assertEqual(sentence.relative_index, 1)
            self.assertEqual(sentence.original_text, 'Sentence 1')
            self.assertEqual(sentence.section.absolute_index, 0)
            self.assertEqual(sentence.section.original_text, 'Section 1')
            sid: Sentence = db.get_sentence_by_id(sentence_id)
            self.assertEqual(sid.absolute_index, 10)
            self.assertEqual(sid.relative_index, 1)
            self.assertEqual(sid.original_text, 'Sentence 1')
            self.assertEqual(sid.section.absolute_index, 0)
            self.assertEqual(sid.section.original_text, 'Section 1')
        finally:
            db.destroy()

    def test_get_sentences(self):
        db = Database()
        try:
            section_id1 = db.add_section(0, 'Section 1')
            db.add_sentence(section_id1, 0, 0, 'Sentence 1')
            db.add_sentence(section_id1, 1, 1, 'Sentence 2')

            section_id2 = db.add_section(1, 'Section 2')
            db.add_sentence(section_id2, 2, 0, 'Sentence 3')
            db.add_sentence(section_id2, 3, 1, 'Sentence 4')

            sentences = list(db.get_sentences())
            self.assertEqual(len(sentences), 4)

            self.assertEqual(sentences[0].absolute_index, 0)
            self.assertEqual(sentences[1].absolute_index, 1)
            self.assertEqual(sentences[2].absolute_index, 2)
            self.assertEqual(sentences[3].absolute_index, 3)

            self.assertEqual(sentences[0].relative_index, 0)
            self.assertEqual(sentences[1].relative_index, 1)
            self.assertEqual(sentences[2].relative_index, 0)
            self.assertEqual(sentences[3].relative_index, 1)

            self.assertEqual(sentences[0].section.absolute_index, 0)
            self.assertEqual(sentences[1].section.absolute_index, 0)
            self.assertEqual(sentences[2].section.absolute_index, 1)
            self.assertEqual(sentences[3].section.absolute_index, 1)

            for sentence in db.get_sentences():
                print(sentence)
        finally:
            db.destroy()

    def test_get_number_of_sections(self):
        db = Database()
        try:
            section_id1 = db.add_section(0, 'Section 1')
            db.add_sentence(section_id1, 0, 0, 'Sentence 1')
            db.add_sentence(section_id1, 1, 1, 'Sentence 2')

            section_id2 = db.add_section(1, 'Section 2')
            db.add_sentence(section_id2, 2, 0, 'Sentence 3')
            db.add_sentence(section_id2, 3, 1, 'Sentence 4')

            self.assertEqual(db.get_number_of_sections(), 2)

            for sentence in db.get_sentences():
                print(sentence)
        finally:
            db.destroy()


    def test_get_number_of_sentences(self):
        db = Database()
        try:
            section_id1 = db.add_section(0, 'Section 1')
            db.add_sentence(section_id1, 0, 0, 'Sentence 1')
            db.add_sentence(section_id1, 1, 1, 'Sentence 2')

            section_id2 = db.add_section(1, 'Section 2')
            db.add_sentence(section_id2, 2, 0, 'Sentence 3')
            db.add_sentence(section_id2, 3, 1, 'Sentence 4')

            self.assertEqual(db.get_number_of_sentences(), 4)

            for sentence in db.get_sentences():
                print(sentence)
        finally:
            db.destroy()

    def test_get_previous_sentence(self):
        db = Database()
        try:
            section_id1 = db.add_section(0, 'Section 1')
            db.add_sentence(section_id1, 0, 0, 'Sentence 1')
            db.add_sentence(section_id1, 1, 1, 'Sentence 2')

            section_id2 = db.add_section(1, 'Section 2')
            db.add_sentence(section_id2, 2, 0, 'Sentence 3')
            db.add_sentence(section_id2, 3, 1, 'Sentence 4')

            sentences = list(db.get_sentences())

            # The first sentence has no previous sentence.
            previous: list[Sentence] = db.get_previous_sentences(sentences[0], 0)
            self.assertEqual(len(previous), 0)
            previous: list[Sentence] = db.get_previous_sentences(sentences[0], 1)
            self.assertEqual(len(previous), 0)

            # The second sentence has the first sentence as previous sentence.
            previous: list[Sentence] = db.get_previous_sentences(sentences[1], 0)
            self.assertEqual(len(previous), 0)
            previous: list[Sentence] = db.get_previous_sentences(sentences[1], 1)
            self.assertEqual(len(previous), 1)
            self.assertEqual(previous[0].absolute_index, 0)
            previous: list[Sentence] = db.get_previous_sentences(sentences[1], 2)
            self.assertEqual(len(previous), 1)
            self.assertEqual(previous[0].absolute_index, 0)

            # The last sentence has many previous sentences.
            previous: list[Sentence] = db.get_previous_sentences(sentences[3], 0)
            self.assertEqual(len(previous), 0)
            previous: list[Sentence] = db.get_previous_sentences(sentences[3], 1)
            self.assertEqual(len(previous), 1)
            self.assertEqual(previous[0].absolute_index, 2)
            previous: list[Sentence] = db.get_previous_sentences(sentences[3], 2)
            self.assertEqual(len(previous), 2)
            self.assertEqual(previous[0].absolute_index, 1)
            self.assertEqual(previous[1].absolute_index, 2)
            previous: list[Sentence] = db.get_previous_sentences(sentences[3], 3)
            self.assertEqual(len(previous), 3)
            self.assertEqual(previous[0].absolute_index, 0)
            self.assertEqual(previous[1].absolute_index, 1)
            self.assertEqual(previous[2].absolute_index, 2)
            previous: list[Sentence] = db.get_previous_sentences(sentences[3], 4)
            self.assertEqual(len(previous), 3)
            self.assertEqual(previous[0].absolute_index, 0)
            self.assertEqual(previous[1].absolute_index, 1)
            self.assertEqual(previous[2].absolute_index, 2)

            # The last sentence has not next sentence.
            next_sentences: list[Sentence] = db.get_next_sentences(sentences[3], 0)
            self.assertEqual(len(next_sentences), 0)
            next_sentences: list[Sentence] = db.get_next_sentences(sentences[3], 1)
            self.assertEqual(len(next_sentences), 0)

            # The first sentence has many next sentences.
            next_sentences: list[Sentence] = db.get_next_sentences(sentences[0], 0)
            self.assertEqual(len(next_sentences), 0)
            next_sentences: list[Sentence] = db.get_next_sentences(sentences[0], 1)
            self.assertEqual(len(next_sentences), 1)
            self.assertEqual(next_sentences[0].absolute_index, 1)
            next_sentences: list[Sentence] = db.get_next_sentences(sentences[0], 2)
            self.assertEqual(len(next_sentences), 2)
            self.assertEqual(next_sentences[0].absolute_index, 1)
            self.assertEqual(next_sentences[1].absolute_index, 2)
            next_sentences: list[Sentence] = db.get_next_sentences(sentences[0], 3)
            self.assertEqual(len(next_sentences), 3)
            self.assertEqual(next_sentences[0].absolute_index, 1)
            self.assertEqual(next_sentences[1].absolute_index, 2)
            self.assertEqual(next_sentences[2].absolute_index, 3)
            next_sentences: list[Sentence] = db.get_next_sentences(sentences[0], 4)
            self.assertEqual(len(next_sentences), 3)
            self.assertEqual(next_sentences[0].absolute_index, 1)
            self.assertEqual(next_sentences[1].absolute_index, 2)
            self.assertEqual(next_sentences[2].absolute_index, 3)
        finally:
            db.destroy()

    def test_get_sentences_by_section_id(self):
        db = Database()
        try:
            section_id1 = db.add_section(0, 'Section 1')
            db.add_sentence(section_id1, 0, 0, 'Sentence 1')
            db.add_sentence(section_id1, 1, 1, 'Sentence 2')

            section_id2 = db.add_section(1, 'Section 2')
            db.add_sentence(section_id2, 2, 0, 'Sentence 3')
            db.add_sentence(section_id2, 3, 1, 'Sentence 4')

            sentences = list(db.get_sentences_by_section_id(section_id1))
            self.assertEqual(len(sentences), 2)
            self.assertEqual(sentences[0].absolute_index, 0)
            self.assertEqual(sentences[1].absolute_index, 1)
            self.assertEqual(sentences[0].original_text, "Sentence 1")
            self.assertEqual(sentences[1].original_text, "Sentence 2")
            sentences = list(db.get_sentences_by_section_id(section_id2))
            self.assertEqual(len(sentences), 2)
            self.assertEqual(sentences[0].absolute_index, 2)
            self.assertEqual(sentences[1].absolute_index, 3)
            self.assertEqual(sentences[0].original_text, "Sentence 3")
            self.assertEqual(sentences[1].original_text, "Sentence 4")
        finally:
            db.destroy()

    def test_get_sections(self):
        db = Database()
        try:
            section_id1 = db.add_section(0, 'Section 1')
            db.add_sentence(section_id1, 0, 0, 'Sentence 1')
            db.add_sentence(section_id1, 1, 1, 'Sentence 2')

            section_id2 = db.add_section(1, 'Section 2')
            db.add_sentence(section_id2, 2, 0, 'Sentence 3')
            db.add_sentence(section_id2, 3, 1, 'Sentence 4')

            sections: list[Section] = []
            for section in db.get_sections():
                sections.append(section)
            self.assertEqual(len(sections), 2)
            self.assertEqual(sections[0].id, section_id1)
            self.assertEqual(sections[0].absolute_index, 0)
            self.assertEqual(sections[0].original_text, 'Section 1')
            self.assertEqual(sections[1].id, section_id2)
            self.assertEqual(sections[1].absolute_index, 1)
            self.assertEqual(sections[1].original_text, 'Section 2')
        finally:
            db.destroy()

if __name__ == '__main__':
    unittest.main()
