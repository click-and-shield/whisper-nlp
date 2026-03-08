# Whisper 

## Introduction 

Whisper explores the use of LLM in the contexte of steganography.

Whisper is the fourth iteration of this exploration.

* The first iteration [Whisper parity](https://github.com/click-and-shield/whisper-parity) uses a naive strategy based on the number of words in paragraphes.
* The second iteration [Whisper verse](https://github.com/click-and-shield/whisper-verse) is similar to the first iteration except that it generates a text instead of using a given pre-existing cover text.
* The third iteration [Whisper hash](https://github.com/click-and-shield/whisper-hash) uses a more advanced strategy. It uses a secret key to hide the message in the cover text. And the strategy relies on digests calculated from paragraphs.
  While the 2 first iterations produce that are not secure (it is very easy to identify the generated document as being a stegano-object), this one produces much better results.  

This iteration brings improvements on the previous ones:
- Like the third iteration, it uses a secret key to hide the message in the cover text.
- Unlike the third iteration, it treats the conver texte sentence by sentence, instead of paragraph by paragraph, thanks to a Natural Language Processing module.
  The result is a much compact cover text.
- Contrary to the previous naive implementation, the current strategy used to select hash functions is based on the result of a HMAC-based Key Derivation Function, used to generate a pseudorandom sequence of bits.
- This version introduces a GUI.
- This version can be used without OpenAI API key, and it can be used with any LLM. It can be configured to generate prompts hat can be pasted in the chat interface of any LLM.
   

Key Terminology:

* Needle: The secret message intended for concealment.
* Haystack: The final generated text containing the hidden information. This is the stegano-object.
* Cover Message: The original text body used as a template or source to generate the haystack. This is the cover text.

## How it works

The algorithm operates using the following components:

*   **Hashing Suite**: A predefined sequence of hashing functions (including `md5`, `sha256`, `sha512`, and the `sha3` family). For a complete list, see [hasher.py](src/whisper/hasher.py).
*   **Secret Key**: A user-provided passphrase.
*   **Cover Message**: A base text provided by the user. Our example uses an [AI-generated analysis of George Orwell's *1984*](tests/data/cover-text-long.txt).
*   **Hidden Message**: The target data to be concealed (the "needle").

The steganographic process follows these steps:

1.  **Binary Encoding**: The "needle" is converted into a raw bitstream. Let *L* be the length of the "needle" in bits.
2.  **Key Derivation**: A *L*-bit long pseudo-randon sequence of bits (*k*) is derived from the secret key using a HMAC-based Key Derivation Function (see function [secret_key_to_bytes](src/whisper/conversion.py)).
3.  **Haystack Construction**:
    For each bit (*b*) at position (*p*) in the bitstream (the bitstream being the binary representation of the "needle"):
    1.  The *p*-th sentence (*Se*) of the cover message is selected.
    2.  A specific hash function (*H*) is chosen from the suite based on the current state of the key (*k*) and the position (*p*).
    3.  The sentence is hashed: $R = H(P)$.
    4.  To increase computational complexity and security, the result is processed again: $S = Argon2(R)$.
    5.  A parity bit (*B*) is calculated by summing the bytes of $R$ modulo 2 ($B = \sum R \pmod 2$).
    6.  **Bit Matching**:
        *   If $B$ matches the target bit $b$, the sentence $Se$ is accepted into the final haystack.
        *   If $B$ does not match, a Large Language Model (LLM) reformulates the sentence $Se$, and the process repeats from step 3.3 until the parity matches.

For a more detailed explanation of the algorithm, see the description for the previous iteration [Whisper hash](https://github.com/click-and-shield/whisper-hash/blob/master/README.md#detailed-description).
The differences are:
- instead of paragraphs, we manipulate sentences.
- the selection of the hash function is based on a pseudo-random generated sequence of bits from the secret key, instead of the secret key itself. 


## Run the example

### Requirements

You need:
- Python 3.13.11 (do **NOT** use Python 3.14 or later !!!). **At the time of writing, the NLP module "spacy" is not compatible with Python 3.14.**
- Optional: A [OpenAI API key](https://platform.openai.com/account/api-keys).

### Prepare the environment

- Create a virtual environment: `python -m venv .venv`
- Activate the virtual environment:
    * linux: `source .venv/bin/activate`
    * windows: `.venv\Scripts\activate.bat`
- Install the dependencies: `pip install -r requirements.txt`.
- Verify that everything is working fine: `python -m unittest discover tests/`

### Run the script


