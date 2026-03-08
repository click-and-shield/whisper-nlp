# Whisper 

## Introduction 

Whisper investigates the application of large language models (LLMs) in the field of steganography.

This is the fourth iteration of that exploration.

* The first iteration [Whisper parity](https://github.com/click-and-shield/whisper-parity) employs a simple strategy based on the number of words in each paragraph.
* The second iteration [Whisper verse](https://github.com/click-and-shield/whisper-verse) follows a similar approach but generates the cover text itself rather than
  relying on pre-existing text.
* The third iteration [Whisper hash](https://github.com/click-and-shield/whisper-hash) introduces a more sophisticated method. It uses a secret key to embed the 
  hidden message and leverages digests computed from paragraphs. While the first two iterations produce insecure
  outputs (easily identifiable as stego-objects), this third version achieves significantly better results.

The current iteration improves upon its predecessors in several ways:

* Like Whisper Hash, it uses a secret key to conceal the message within the cover text.
* Unlike Whisper Hash, it processes the cover text sentence by sentence instead of paragraph by paragraph, thanks to a Natural Language Processing module, resulting in a more compact cover text.
* The selection of hash functions is now driven by a pseudo-random sequence of bits generated via an HMAC-based Key Derivation Function, rather than directly from the secret key, making the embedding strategy more robust.
* This version introduces a graphical user interface (GUI) for ease of use.
* It can be used without an OpenAI API key and is compatible with any LLM. The tool can also generate prompts that can be directly pasted into the chat interface of any LLM.   

Key Terminology:

* **Needle**: The secret message intended for concealment.
* **Stegano-object**: The final generated text containing the hidden information.
* **Cover text**: The original text body used as a template or source to generate the haystack.

## How it works

The algorithm operates using the following components:

*   **Hashing Suite**: A predefined sequence of hashing functions (including `md5`, `sha256`, `sha512`, and the `sha3` family). For a complete list, see [hasher.py](src/whisper/hasher.py).
*   **Secret Key**: A user-provided passphrase.
*   **Cover text**: A base text provided by the user. Our example uses an [AI-generated analysis of George Orwell's *1984*](tests/data/cover-text-long.txt).
*   **Hidden Message**: The target data to be concealed (the "needle").

The steganographic process follows these steps:

1.  **Binary Encoding**: The "needle" is converted into a raw bitstream. Let *L* be the length of the "needle" in bits.
2.  **Key Derivation**: A *L*-bit long pseudo-randon sequence of bits (*k*) is derived from the secret key using a HMAC-based Key Derivation Function (see function [secret_key_to_bytes](src/whisper/conversion.py)).
3.  **Stegano-object Construction**:
    For each bit (*b*) at position (*p*) in the bitstream (the bitstream being the binary representation of the "needle"):
    1.  The *p*-th sentence (*Se*) of the cover message is selected.
    2.  A specific hash function (*H*) is chosen from the suite based on the current state of the key (*k*) and the position (*p*).
    3.  The sentence is hashed: $R = H(P)$.
    4.  To increase computational complexity and security, the result is processed again: $S = Argon2(R)$.
    5.  A parity bit (*B*) is calculated by summing the bytes of $R$ modulo 2 ($B = \sum R \pmod 2$).
    6.  **Bit Matching**:
        *   If $B$ matches the target bit $b$, the sentence $Se$ is accepted into the final haystack.
        *   If $B$ does not match, a Large Language Model (LLM) reformulates the sentence $Se$, and the process repeats from step 3.3 until the parity matches.

For a more detailed explanation of the underlying algorithm, see the previous iteration, [Whisper hash](https://github.com/click-and-shield/whisper-hash/blob/master/README.md#detailed-description). The main differences are:
* Sentences are manipulated instead of paragraphs.
* The selection of hash functions is based on a pseudo-random sequence derived from the secret key, rather than the key itself.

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

#### Hide a message using an OpenAI API key

    cd app
    python hide.py

![](doc/main-gui.png)

1. select the file that contains the message to hide.
2. select the file that contains the cover text.
3. select the path to the file that will be created.
4. select the language (English, French or Spanish).
5. enter the secret key.
6. check the checkbox "I have an OpenAI token."
7. select the file that contains the OpenAI API token.
8. click on "whisper."

![](doc/gui1.png)

A window will appear with the progress of the steganography.

![](doc/gui2.png)

#### Hide a message without an OpenAI API key

    cd app
    python hide.py

![](doc/main-gui.png)

1. select the file that contains the message to hide.
2. select the file that contains the cover text.
3. select the path to the file that will be created.
4. select the language (English, French or Spanish).
5. enter the secret key.
6. click on "whisper."

![](doc/gui3.png)

A window will appear with. It presents a sentence to reformulate (1), and a prompt for the LLM (2).

![](doc/gui4.png)

1. click on the button "Copy the prompt." (3) This will copy the prompt to the clipboard.
2. paste the prompt in the chat interface of your LLM (into your WEB browser - Chrone, Firefox...).

Then:

1. paste the response of the LLM (into the text box of the GUI) by clicking on the button "Paste." (1)
2. click on the button "Test the reformulation." (2)

![](doc/gui5.png)

* If you see an error message (in red), it means that the reformulation produced by the LLM is not valid.
  You need to submit the reformulation prompt again. Please note that the LLM will generate a different 
  reformulation each time you submit the prompt. 
* Otherwise, the reformulation is valid.

#### Reveal a message

    cd app
    python reveal.py --verbose secret-key ../tests/data/haystack.txt message.txt

