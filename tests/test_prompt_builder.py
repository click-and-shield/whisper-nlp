# Usage:
# python3 -m unittest -v test_prompt_builder.py

import unittest
import os
import sys
import json

CURRENT_DIR=os.path.dirname(os.path.abspath(__file__))
SEARCH_PATH=os.path.abspath(os.path.join(CURRENT_DIR, os.path.pardir, 'src'))
sys.path.insert(0, SEARCH_PATH)



from whisper.prompt_builder import PromptBuilder

class TestPrompt(unittest.TestCase):

    def test_generate_prompt_api(self):
        prompt: dict[str, str] = PromptBuilder.generate_prompt_api('english', 'previous', 'sentence', 'following')
        print("\n\n%s\n\n" % json.dumps(prompt, indent=2))

    def test_generate_prompt_web(self):
        prompt: str = PromptBuilder.generate_prompt_web('english', 'previous', 'sentence', 'following')
        print("\n\n%s\n\n" % prompt)


if __name__ == '__main__':
    unittest.main()
