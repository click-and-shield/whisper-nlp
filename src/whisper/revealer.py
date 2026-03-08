from typing import cast, Generator
from dataclasses import dataclass
import os

from .sentencizer import Sentencizer
from .app_exception import AppException
from .conversion import Conversion, Byte, Bit
from .sectionizer import read_sections_from_file
from .sentencizer import read_sentences_from_section
from .hasher import Hasher

@dataclass
class RevealerConfig:
    language_code: str
    """The language code (ex. "en") of the cover text."""
    length_encoding: int
    """The length encoding to use (16 or 64 bits)."""
    haystack_path: str
    """The path to the message that contains the hidden document."""
    output_path: str
    """The path to the output file."""
    secret_key: str
    """The secret key."""
    overwrite: bool = False
    """Whether to overwrite the output file if it already exists."""
    verbose: bool = False

class Revealer:

    def __init__(self, config: RevealerConfig):
        self.check_config(config)
        self.config: RevealerConfig = config

        # Read the beginning of the haystack to get the length of the needle (including the length of the
        # "length prefix" - 16 or 64 bits), in bytes.
        self.needle_length_bits: int = self.config.length_encoding + 8 * self.get_needle_length() # bits

        if self.config.verbose: print(f'Length of the haystack: {self.needle_length_bits} bits', flush=True)

        # Generate a pseudo-random list of bytes the size of the needle (derived from the secret key).
        # Note: one sentence codes for one bit.
        try:
            self.key: list[Byte] = Conversion.secret_key_to_bytes(self.config.secret_key, self.needle_length_bits)
        except Exception as e:
            raise AppException(f'Error while deriving key from secret: {e}', fatal=True)

    @staticmethod
    def check_config(config: RevealerConfig) -> None:
        if not Sentencizer.check_language(config.language_code):
            raise AppException(f'Language "{config.language_code}" is not supported.', fatal=True, unexpected=True)
        if config.length_encoding not in [16, 64]:
            raise AppException(f'Length encoding ({config.length_encoding}) is not supported.', fatal=True, unexpected=True)
        if os.path.exists(config.output_path):
            if not config.overwrite:
                raise AppException(f'Output file "{config.output_path}" already exists.')
            os.remove(config.output_path)
        if not os.path.exists(config.haystack_path):
            raise AppException(f'Cover text file "{config.haystack_path}" does not exist.')

    def get_needle_length(self) -> int:
        """Return the length of the needle, in bytes."""
        # Generate a pseudo-random list of bytes the size of the length encoding (derived from the secret key)
        try:
            key: list[Byte] = Conversion.secret_key_to_bytes(self.config.secret_key, self.config.length_encoding)
        except Exception as e:
            raise AppException(f'Error while deriving key from secret: {e}', fatal=True)

        try:
            stop: bool = False
            count: int = 0
            length: list[Bit] = []
            for section in read_sections_from_file(self.config.haystack_path):
                if self.config.verbose: print("\nSECTION:\n\n[%s]\n" % section)

                for sentence in read_sentences_from_section(section, self.config.language_code):
                    algo: str = Hasher.get_algo_name(key[count])
                    if self.config.verbose: print("%-03d - %d (%10s): %s" % (count, self.config.length_encoding, algo, sentence))

                    _, bit = Hasher.get_parity(algo, sentence, verbose=False)
                    length.append(cast(Bit, bit))
                    count += 1
                    if count >= self.config.length_encoding:
                        stop = True
                        if self.config.verbose: print("\n")
                        break
                if stop: break

            if self.config.length_encoding == 16:
                return Conversion.bit_list_to_int16(length)
            elif self.config.length_encoding == 64:
                return Conversion.bit_list_to_int64(length)
            else:
                raise AppException(f'Invalid length encoding {self.config.length_encoding}.', fatal=True, unexpected=True)
        except Exception as e:
            raise AppException(f'Error while extracting the length of the haystack: {e}', fatal=True)

    def reveal(self) -> Generator[str, None, None]:
        try:
            count: int = 0
            needle_bits: list[Bit] = []
            stop: bool = False

            for section in read_sections_from_file(self.config.haystack_path):
                for sentence in read_sentences_from_section(section, self.config.language_code):

                    # Skip the length prefix (16 or 64 bits => 16 or 64 sentences).
                    if self.config.verbose: print(".%-04d / %-06d ->" % (count, self.needle_length_bits), end=" ", flush=True)
                    if count < self.config.length_encoding:
                        if self.config.verbose: print("SKIP", flush=True)
                        count += 1
                        yield sentence
                        continue
                    elif count >= self.needle_length_bits:
                        if self.config.verbose: print("END", flush=True)
                        stop = True
                        break

                    if self.config.verbose: print("CONTINUE", end=' ', flush=True)
                    count += 1

                    # Start reading the haystack.
                    algo: str = Hasher.get_algo_name(self.key[count-1])
                    bit = Hasher.get_parity(algo, sentence, verbose=False)[1]
                    if self.config.verbose:
                        if self.config.verbose: print(f"%-12s: %d" % (algo, bit))

                    needle_bits.append(cast(Bit, bit))
                    yield sentence
                    if count >= self.needle_length_bits:
                        break
                if stop: break

            # Convert the list of bits to bytes.
            needle: bytes = Conversion.bit_list_to_bytes(needle_bits)

            if os.path.exists(self.config.output_path):
                if self.config.overwrite:
                    os.remove(self.config.output_path)
                else:
                    raise AppException(f'Output file "{self.config.output_path}" already exists.')

            with open(self.config.output_path, 'wb') as f:
                f.write(needle)
        except Exception as e:
            raise AppException(f'Error while extracting the haystack: {e}', fatal=True)
