# Usage:
#    python -m unittest -v test_spacy.py

import re
import unittest
import spacy

class TestSpacy(unittest.TestCase):

    def test_spacy_1(self):

        text: str = """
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

        text = re.sub(r"((\r?\n)|\s+)+", " ", text)
        nlp = spacy.load("en_core_web_sm")
        doc = nlp(text)

        sentences: list[str] = [sent.text.strip() for sent in doc.sents]

        for i, sentence in enumerate(sentences, start=1):
            print(f"Phrase {i} : {sentence}")

    def test_spacy_2(self):

        text: str = """
            This is a sentence. This is another sentence:
            
            Hello ! How are you ?                
        """

        text = re.sub(r"^\s+", "", text)
        text = re.sub(r"((\r?\n)|\s+)+", " ", text, flags=re.MULTILINE)
        nlp = spacy.load("en_core_web_sm")
        doc = nlp(text)

        sentences: list[str] = [sent.text.strip() for sent in doc.sents]

        for i, sentence in enumerate(sentences, start=1):
            print(f"Phrase {i} : {sentence}")

if __name__ == '__main__':
    unittest.main()


