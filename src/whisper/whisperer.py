import os
from typing import cast, Tuple, Optional, Generator
from dataclasses import dataclass
import json
from pathlib import Path

from .sectionizer import read_sections_from_file
from .sentencizer import read_sentences_from_section, Sentencizer
from .database import Database, Sentence
from .message import Message
from .conversion import Conversion, Byte, Bit
from .hasher import Hasher
from .app_exception import AppException
from .types import Vector
from .chat_gpt import ChatGPT, Request, Message as GptMessage, MessageType as GptMessageType
from .prompt_builder import PromptBuilder

@dataclass
class WhisperConfig:
    language_code: str
    """The language code (ex. "en") of the cover text."""
    length_encoding: int
    """The length encoding to use (16 or 64 bits)."""
    covertext_path: str
    """The path to the cover text file."""
    needle_path: str
    """The path to the message to hide."""
    output_path: str
    """The path to the output file."""
    secret_key: str
    """The API key to use for the automated ChatGPT API processing mode."""
    context_length: int = 3
    """The secret key to use for generating the pseudo-random key."""
    chat_gpt_api_key: Optional[str] = None
    """The number of previous and next sentences to use as context for reformulation."""
    debug_dir: Optional[str] = None
    """The directory to use for storing debug files."""
    overwrite: bool = False
    """Whether to overwrite the output file if it already exists."""

@dataclass
class Reformulation:
    original_text: str
    """The original sentence."""
    reformulation: str
    """The reformulation of the sentence."""

class Whisperer:

    def __init__(self, config: WhisperConfig) -> None:
        self.check_config(config)
        self.config: WhisperConfig = config
        self.db: Optional[Database] = None
        self.initialized: bool = False
        self.test_mode: bool = False
        """
        This parameter is used when testing the whisperer with the ChatGPT API.
        Is True, then the ChatGPT API is not called and the original sentence is returned instead.
        This allows testing the algorithm without consuming the API quota.
        """

        # Load the message to hide
        try:
            self.needle: Vector = Message.load_text_file_as_vector(self.config.needle_path, self.config.length_encoding)
        except Exception as e:
            raise AppException(f'Error while loading the message to hide ({self.config.needle_path}): {e}', fatal=True)

        # Generate a pseudo-random list of bytes the size of the needle (derived from the secret key)
        try:
            self.key: list[Byte] = Conversion.secret_key_to_bytes(self.config.secret_key, len(self.needle))
        except Exception as e:
            raise AppException(f'Error while deriving key from secret: {e}', fatal=True)

    def set_test_mode(self, test_mode: bool = True) -> None:
        """
        This method is called when testing the whisperer with the ChatGPT API.
        By setting test_mode to True, the ChatGPT API is not called and the original sentence is returned instead.
        It allows testing the algorithm without consuming the API quota.
        """
        self.test_mode = test_mode

    @staticmethod
    def check_config(config: WhisperConfig) -> None:
        """Check that the configuration is valid."""
        if not Sentencizer.check_language(config.language_code):
            raise AppException(f'Language "{config.language_code}" is not supported.', fatal=True, unexpected=True)
        if config.length_encoding not in [16, 64]:
            raise AppException(f'Length encoding ({config.length_encoding}) is not supported.', fatal=True, unexpected=True)
        if config.context_length < 0:
            raise AppException(f'Context length ({config.context_length}) must be non-negative.', fatal=True, unexpected=True)
        if os.path.exists(config.output_path):
            if not config.overwrite:
                raise AppException(f'Output file "{config.output_path}" already exists.')
            os.remove(config.output_path)
        if not os.path.exists(config.covertext_path):
            raise AppException(f'Cover text file "{config.covertext_path}" does not exist.')
        if not os.path.exists(config.needle_path):
            raise AppException(f'Message to hide file "{config.needle_path}" does not exist.')
        if config.debug_dir is not None and not os.path.isdir(config.debug_dir):
            raise AppException(f'Debug directory "{config.debug_dir}" does not exist.')

    def load_cover_text(self) -> Generator[str, None, None]:
        """Load the cover text from the file sentence by sentence, yielding each sentence as a string."""
        try:
            self.db = Database()
        except Exception as e:
            raise AppException(f'Error while creating the database: {e}', fatal=True)

        try:
            section_absolute_index: int = 0
            sentence_absolute_index: int = 0

            for section in read_sections_from_file(self.config.covertext_path):
                sentence_relative_index: int = 0
                section_id: int = self.db.add_section(section_absolute_index, section)
                for sentence in read_sentences_from_section(section, self.config.language_code):
                    yield sentence
                    self.db.add_sentence(section_id, sentence_absolute_index, sentence_relative_index, sentence)
                    sentence_absolute_index += 1
                    sentence_relative_index += 1
                section_absolute_index += 1
        except Exception as e:
            raise AppException(f'Error while loading the cover text: {e}', fatal=True)

    def init_database(self) -> Generator[Tuple[str, Optional[bool]], None, None]:
        """
        Initialize the database by loading the cover text and computing sentence parity.

        Yields:
            Tuple[str, Optional[bool]]: During the first phase, yields tuples containing
                the original sentence text and None. During the second phase, yields tuples
                containing the original sentence text and a boolean indicating whether
                reformulation is required.
        """
        # Load the cover text into the database.
        for sentence in self.load_cover_text():
            yield sentence, None

        if self.db.get_number_of_sentences() < len(self.needle):
            raise AppException(
                'The cover text is too short - choose a text that contains at least %d sentences (got %d sentences)' % (
                    len(self.needle), self.db.get_number_of_sentences()))

        # For each sentence, compute its parity and set the constraint accordingly (need reformulation or not).
        # Note: the instructions below should not fail.
        try:
            for i in range(len(self.needle)):
                expected_parity: int = self.needle[i]
                algo: str = Hasher.get_algo_name(self.key[i])
                sentence = self.db.get_sentence_by_absolute_index(i)
                _, current_parity = Hasher.get_parity(algo, sentence.original_text)
                need_reformulation: bool = current_parity != expected_parity
                self.db.set_sentence_constraint(sentence.id, cast(Bit, expected_parity), algo, need_reformulation)
                yield sentence.original_text, need_reformulation
        except Exception as e:
            self.db.destroy()
            raise AppException(f'Error while initializing database: {e}', fatal=True)

    def init(self) -> Generator[Tuple[str, Optional[bool]], None, None]:
        # Initialize the database
        for data in self.init_database():
            yield data
        self.initialized = True

    @staticmethod
    def call_chat_gpt(sentence: str, language_name: str, context: Tuple[str, str], chat_gpt_api_key: str) -> Tuple[list[dict[str, str]], str]:
        """Call the ChatGPT API with the given request and return the response."""
        chat_gpt = ChatGPT(chat_gpt_api_key)
        previous_text: str = context[0]
        next_text: str = context[1]

        request_data: dict[str, str] = PromptBuilder.generate_prompt_api(language_name, previous_text, sentence, next_text)
        request: Request = Request(messages=[
            GptMessage(GptMessageType.SYSTEM, request_data['system']),
            GptMessage(GptMessageType.USER, request_data['user'])
        ])
        response_json: str = chat_gpt.call(request)  # this is a JSON string
        response_data: dict[str, str] = json.loads(response_json)
        return request.to_dict(), response_data['result']

    def dump_request(self, request: list[dict[str, str]], response: str, sentence_index:int, attempt: int) -> None:
        """Dump the request to the OpenAi API, and its response to files in the debug directory."""
        if self.config.debug_dir is None:
            return
        suffix: str = '%04d-%02d' % (sentence_index, attempt)
        req_path: Path = Path(self.config.debug_dir) / f'chat-gpt-call-{suffix}.md'
        with open(req_path, 'w', encoding='utf-8') as f:
            print('# REQUEST %s\n\n' % suffix, file=f)
            print("```json\n%s\n```\n\n" % json.dumps(request, indent=2), file=f)
            print('# RESPONSE\n\n', file=f)
            print("```\n%s\n```\n\n" % response, file=f)

    @staticmethod
    def check_reformulation(reformulation: str, hash_function: str, expected_bit: Bit) -> bool:
        """
        Check whether the reformulation is suitable.

        A reformulation is suitable if:

        F(hash_function, reformulation) == expected_bit

        Please see the implementation if function F: `Hasher.get_parity`.
        """
        _, current_parity = Hasher.get_parity(hash_function, reformulation)
        return current_parity == expected_bit

    def process_valid_sentences(self) -> Generator[Reformulation, None, None]:
        """
        Process sentences extracted from the cover text that do not need reformulation.

        This method returns a generator that yields `Reformulation` objects. Each `Reformulation` object contains:
        - the original sentence,
        - and its reformulation (that identical to the original sentence).
        """
        for sentence in self.db.get_sentences_already_valid():
            if not sentence.need_reformulation:
                # The sentence does not need reformulation, so we can skip it.
                self.db.set_sentence_reformulation(sentence.id, sentence.original_text)
                yield Reformulation(original_text=sentence.original_text, reformulation=sentence.original_text)

    def save_reformulation(self, sentence_id: int, reformulation: str) -> None:
        """Save the reformulation in the database."""
        self.db.set_sentence_reformulation(sentence_id, reformulation)

    def process_with_openai_api_token(self) -> Generator[Reformulation, None, None]:
        """
        Process sentences extracted from the cover text without using the OpenAI API token.

        This method returns a generator that yields `Reformulation` objects. Each `Reformulation` object contains:
        - the original sentence,
        - and its reformulation (that may be the same as the original sentence).
        """
        language_name = Sentencizer.get_language_english_name(self.config.language_code)

        # Process valid sentences first.
        for reformulation in self.process_valid_sentences():
            yield reformulation

        # Process sentences that need reformulation.
        for sentence in self.db.get_sentences_to_reformulate():
            attempt: int = 0

            while True:
                attempt += 1

                # The sentence needs reformulation, so we ask ChatGPT to generate a reformulation.
                previous_sentences: list[Sentence] = self.db.get_previous_sentences(sentence, self.config.context_length)
                next_sentences: list[Sentence] = self.db.get_next_sentences(sentence, self.config.context_length)

                if self.test_mode:
                    reformulation = sentence.original_text
                    self.save_reformulation(sentence.id, reformulation)
                    yield Reformulation(original_text=sentence.original_text, reformulation=reformulation)
                    break
                else:
                    request, reformulation = Whisperer.call_chat_gpt(sentence=sentence.original_text,
                                                                     language_name=language_name,
                                                                     context=(' '.join(s.original_text for s in previous_sentences), ' '.join(s.original_text for s in next_sentences)),
                                                                     chat_gpt_api_key=self.config.chat_gpt_api_key)
                    self.dump_request(request, reformulation, sentence.absolute_index, attempt)
                    # Is the reformulation suitable?
                    if Whisperer.check_reformulation(reformulation, sentence.hash, sentence.expected_bit):
                        self.save_reformulation(sentence.id, reformulation)
                        yield Reformulation(original_text=sentence.original_text, reformulation=reformulation)
                        break

    def process_without_openai_api_token(self) -> Generator[Tuple[Sentence, list[Sentence], list[Sentence], str], None, None]:
        """
        Process sentences extracted from the cover text without using the OpenAI API token.

        This method returns a generator that yields the following tuples:
        - the sentence to be reformulated,
        - the sentences that precede the sentence to be reformulated,
        - the sentences that follow the sentence to be reformulated,
        - the prompt to be sent to the ChatGPT WEB form.
        """
        # Process valid sentences first.
        for _ in self.process_valid_sentences():
            pass

        # Process sentences that need reformulation.
        language_name = Sentencizer.get_language_english_name(self.config.language_code)
        for sentence in self.db.get_sentences_to_reformulate():
            previous_sentences: list[Sentence] = self.db.get_previous_sentences(sentence, self.config.context_length)
            next_sentences: list[Sentence] = self.db.get_next_sentences(sentence, self.config.context_length)
            prompt = PromptBuilder.generate_prompt_web(language=language_name,
                                                       previous=' '.join(s.original_text for s in previous_sentences),
                                                       sentence=sentence.original_text,
                                                       following=' '.join(s.original_text for s in next_sentences))
            yield sentence, previous_sentences, next_sentences, prompt

    def dump_haystack(self) -> None:
        """Dump the reformulation to the output file (called the haystack)."""
        with open(self.config.output_path, 'w', encoding='utf-8') as f:
            for section in self.db.get_sections():
                sentences: list[Sentence] = self.db.get_sentences_by_section_id(section.id)
                paragraph: str = "\n".join([s.reformulation for s in sentences])
                f.write(f'{paragraph}\n\n')

    def whisper_with_openai_api_token(self) -> Generator[Reformulation, None, None]:
        """
        Run the whispering process: hide the needle in the cover text.

        Before calling this method, you must call init() to initialize the Whisperer object.
        This method returns a generator that yields the reformulations of the sentences that need reformulation.
        """
        if not self.initialized:
            raise AppException('The database has not been initialized yet (Make sure to call init_process() before calling whisper()).', fatal=True, unexpected=True)
        for reformulation in self.process_with_openai_api_token():
            yield reformulation
        self.dump_haystack()

    def whisper_without_openai_api_token(self) -> Generator[Tuple[Sentence, list[Sentence], list[Sentence], str], None, None]:
        """
        Run the whispering process: hide the needle in the cover text.

        Before calling this method, you must call init() to initialize the Whisperer object.
        This method returns a generator that yields the following tuples:
        - the sentence to be reformulated,
        - the sentences that precede the sentence to be reformulated,
        - the sentences that follow the sentence to be reformulated,
        - the prompt to be sent to the ChatGPT WEB form.
        """
        if not self.initialized:
            raise AppException('The database has not been initialized yet (Make sure to call init_process() before calling whisper()).', fatal=True, unexpected=True)

        for sentence, previous_sentences, next_sentences, prompt in self.process_without_openai_api_token():
            print("Before")
            yield sentence, previous_sentences, next_sentences, prompt
            print("After")

        # self.dump_haystack()

    def destroy(self) -> None:
        """Free all resources used by the Whisperer object."""
        # Remove the database file.
        if self.db is not None:
            self.db.destroy()
