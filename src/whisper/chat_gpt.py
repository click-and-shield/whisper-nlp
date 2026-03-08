from enum import Enum
from typing import Union, Optional, cast
from openai import OpenAI
from openai.types.chat import (
    ChatCompletionSystemMessageParam,
    ChatCompletionUserMessageParam,
    ChatCompletionAssistantMessageParam,
    ChatCompletion
)
from pathlib import Path


class MessageType(Enum):
    SYSTEM = "SYSTEM"
    ASSISTANT = "ASSISTANT"
    USER = "USER"
    USER_INIT = "USER_INIT"
    USER_TERMINAL = "USER_TERMINAL"

class Role(Enum):
    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"

class Message:
    """Implementation of the OpenAI ChatCompletion API message format.
    This message is characterized by its role its type:
    - SYSTEM: this type of message is associated with the "system" role.
              See the OpenAI documentation for more information.
    - ASSISTANT: this type of message is associated with the "assistant" role.
                 See the OpenAI documentation for more information.
    - USER: this type of message is associated with the "user" role.
            See the OpenAI documentation for more information.
    - USER_INIT: this type of message is associated with the "user" role.
                 There is only one USER_INIT message per request.
                 This message is sent before the first message is type "USER".
    - USER_TERMINAL: this type of message is associated with the "user" role.
                     There is only one USER_INIT message per request.
                     This message is sent after the last message is type "USER".
    """

    def __init__(self, message_type: MessageType, content: str) -> None:
        self.content: str = content
        self.role: Optional[Role] = None
        self.user_first: bool = False
        self.user_last: bool = False

        if message_type == MessageType.SYSTEM:
            self.role: Role = Role.SYSTEM
        elif message_type == MessageType.USER_INIT:
            self.role: Role = Role.USER
            self.user_first = True
        elif message_type == MessageType.USER_TERMINAL:
            self.role: Role = Role.USER
            self.user_last = True
        elif message_type == MessageType.USER:
            self.role: Role = Role.USER
        elif message_type == MessageType.ASSISTANT:
            self.role: Role = Role.ASSISTANT
        else:
            raise ValueError("Invalid message type: {}".format(message_type))

    def to_dict(self) -> dict[str, str]:
        return {'role': self.role.value, 'content': self.content}

class Request:
    """Implementation of the OpenAI API request format (a list of messages)."""

    @staticmethod
    def sort_messages(messages: list[Message]) -> list[Message]:
        first_user: Optional[Message] = None
        last_user: Optional[Message] = None
        user_messages: list[Message] = []
        others: list[Message] = []

        """Checks that the list of messages contains only valid message types."""
        for message in messages:
            if message.role != Role.USER:
                others.append(message)
                continue
            if message.user_first:
                if first_user is not None:
                    raise ValueError("More than one USER_INIT message found in the request.")
                first_user = message
            elif message.user_last:
                if last_user is not None:
                    raise ValueError("More than one USER_TERMINAL message found in the request.")
                last_user = message
            else:
                user_messages.append(message)
        if first_user is not None:
            user_messages.insert(0, first_user)
        if last_user is not None:
            user_messages.append(last_user)
        return user_messages + others

    def __init__(self, messages: list[Message]) -> None:
        self.messages: list[Message] = Request.sort_messages(messages)

    def to_dict(self) -> list[dict[str, str]]:
        result: list[dict[str, str]] = []
        for message in self.messages:
            result.append(message.to_dict())
        return result

class ChatGPT:

    DEFAULT_MODEL: str = "gpt-5.1"
    DEFAULT_TEMPERATURE: float = 0.8
    DEFAULT_TOP_P: float = 0.95

    def __init__(self, token: str, client_options: Optional[dict[str, str]]=None, model: str=DEFAULT_MODEL, temperature: float=DEFAULT_TEMPERATURE, top_p: float=DEFAULT_TOP_P):
        if client_options is None:
            client_options = {}
        # Configuration for the request
        self.model: str = model
        self.temperature: float = temperature
        self.top_p: float = top_p
        # Configuration for the client
        self.token: str = token
        self.options: dict[str, str] = client_options if client_options is not None else {}
        self.client = OpenAI(api_key=token, **self.options)

    @staticmethod
    def load_token(path: str) -> str:
        token_file = Path(path)

        if not token_file.exists():
            raise FileNotFoundError('Token file not found : {}".'.format(path))

        try:
            st = token_file.stat()
            if st.st_mode & 0o077:
                print('The token file "{}" permission should be 600 (rw-------)'.format(path))
        except Exception:
            pass

        token = token_file.read_text(encoding="utf-8").strip()

        if not token:
            raise ValueError('The token file "{}" is empty.'.format(path))

        return token

    @staticmethod
    def list_to_chat_messages(messages: list[dict[str, str]]) -> list[
        Union[ChatCompletionSystemMessageParam, ChatCompletionUserMessageParam, ChatCompletionAssistantMessageParam]]:
        result: list[Union[ChatCompletionSystemMessageParam, ChatCompletionUserMessageParam, ChatCompletionAssistantMessageParam]] = []
        message: dict[str, str]
        for message in messages:
            if message["role"] == "system":
                result.append(ChatCompletionSystemMessageParam(role="system", content=message["content"]))
            elif message["role"] == "assistant":
                result.append(ChatCompletionAssistantMessageParam(role="assistant", content=message["content"]))
            elif message["role"] == "user":
                result.append(ChatCompletionUserMessageParam(role="user", content=message["content"]))
            else:
                raise ValueError(f"Invalid role: {message['role']}")
        return result

    def call(self, request: Request) -> str:
        """
        Processes a chatbot request by communicating with the ChatGPT client and returns the generated response content.

        The function interacts with the `ChatGPT` API using the configured parameters, converts the input request
        to the appropriate format for the model, and retrieves the response content. If no response is returned
        from the API call, an exception is raised.

        :param request: The input request containing the messages for the chatbot communication.
        :type request: Request
        :return: The chatbot-generated response content.
        :rtype: str
        :raises RuntimeError: If the ChatGPT response object is None.
        """
        response: ChatCompletion = self.client.chat.completions.create(
            model=self.model,
            temperature=self.temperature,
            top_p=self.top_p,
            messages=ChatGPT.list_to_chat_messages(request.to_dict())
        )
        if response is None:
            raise RuntimeError("ChatGPT response is None")
        return response.choices[0].message.content


