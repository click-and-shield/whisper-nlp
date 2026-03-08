# Usage:
# python -m unittest -v test_chat_gpt.py

import unittest
import sys
import os
from typing import cast

CURRENT_DIR=os.path.dirname(os.path.abspath(__file__))
SEARCH_PATH=os.path.abspath(os.path.join(CURRENT_DIR, os.path.pardir, 'src'))
# $env:OPENAI_API_KEY = "..."
OPENAI_API_KEY = os.environ.get('OPENAI_API_KEY')
sys.path.insert(0, SEARCH_PATH)

from whisper.chat_gpt import ChatGPT, MessageType, Role, Message, Request

class TestChatGPT(unittest.TestCase):

    SKIP_TESTS: bool = False

    @classmethod
    def setUpClass(cls):
        if OPENAI_API_KEY is None:
            print("OPENAI_API_KEY environment variable is not set.")
            print("Unit tests that use ChatGPT will be skipped.")
            TestChatGPT.SKIP_TESTS = True


    def test_message_init(self):
        message = Message(MessageType.USER, "Hello")
        self.assertEqual(message.role, Role.USER)
        self.assertEqual(message.content, "Hello")

    def test_request_init(self):
        request = Request(
            [
                Message(MessageType.SYSTEM, "System message"),
                Message(MessageType.USER, "User message 1"),
                Message(MessageType.USER, "User message 2"),
            ]

        )
        self.assertEqual(len(request.messages), 3)

        self.assertEqual(request.messages[0].role, Role.USER)
        self.assertEqual(request.messages[0].content, "User message 1")
        self.assertEqual(request.messages[1].role, Role.USER)
        self.assertEqual(request.messages[1].content, "User message 2")
        self.assertEqual(request.messages[2].role, Role.SYSTEM)
        self.assertEqual(request.messages[2].content, "System message")

    def test_call(self):
        if TestChatGPT.SKIP_TESTS:
            return
        chat_gpt = ChatGPT(OPENAI_API_KEY, temperature=0.0, top_p=1.0)
        request: Request = Request([
            Message(MessageType.SYSTEM, "You are a precise API."),
            Message(MessageType.USER, "Return exactly this JSON and nothing else: {\"status\":\"OK\"}"),
        ])
        response: str = chat_gpt.call(request)
        self.assertEqual(response, '{"status":"OK"}')

    def test_sort_messages_1(self):
        m0: Message = Message(MessageType.USER_TERMINAL, "user terminal")
        m1: Message = Message(MessageType.USER, "user 1")
        m2: Message = Message(MessageType.USER, "user 2")
        m3: Message = Message(MessageType.USER_INIT, "user init")
        m4: Message = Message(MessageType.ASSISTANT, "user assistant")
        m5: Message = Message(MessageType.SYSTEM, "user system")
        messages: list[Message] = [m0, m1, m2, m3, m4, m5]

        sorted_messages: list[Message] = Request.sort_messages(messages)
        self.assertEqual(sorted_messages[0], m3)
        self.assertEqual(sorted_messages[1], m1)
        self.assertEqual(sorted_messages[2], m2)
        self.assertEqual(sorted_messages[3], m0)
        self.assertEqual(sorted_messages[4], m4)
        self.assertEqual(sorted_messages[5], m5)

    def test_sort_messages_2(self):
        m0: Message = Message(MessageType.USER_INIT, "user init 1")
        m1: Message = Message(MessageType.USER, "user 1")
        m2: Message = Message(MessageType.USER, "user 2")
        m3: Message = Message(MessageType.USER_INIT, "user init 2")
        m4: Message = Message(MessageType.ASSISTANT, "user assistant")
        m5: Message = Message(MessageType.SYSTEM, "user system")
        messages: list[Message] = [m0, m1, m2, m3, m4, m5]
        self.assertRaises(ValueError, Request.sort_messages, messages)

    def test_sort_messages_3(self):
        m0: Message = Message(MessageType.USER_TERMINAL, "user terminal 1")
        m1: Message = Message(MessageType.USER, "user 1")
        m2: Message = Message(MessageType.USER, "user 2")
        m3: Message = Message(MessageType.USER_TERMINAL, "user terminal 2")
        m4: Message = Message(MessageType.ASSISTANT, "user assistant")
        m5: Message = Message(MessageType.SYSTEM, "user system")
        messages: list[Message] = [m0, m1, m2, m3, m4, m5]
        self.assertRaises(ValueError, Request.sort_messages, messages)


if __name__ == '__main__':
    unittest.main()

