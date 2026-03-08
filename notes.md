
Find path to the Python interpreter (PowerShell): 

    (get-command python.exe).Path 

Reinstall **Python 3.13** on Windows:

1. Exit from the current virtual environment: `deactivate`
2. Delete the current virtual environment: `rmdir .venv`
3. Create a new virtual environment vith Python 3.13: `py install 3.13` and then `py -3.13 -m venv .venv`
4. Activate the virtual environment: `.\.venv\Scripts\activate`
5. Check the Python version: `python --version`
6. check the pip version: `pip --version`
7. Test if tkinter is installed: `python -c "import tkinter;"` 

> **WARNING**: Spacy only supports Python 3.13 right now (see https://github.com/aws/serverless-application-model/issues/3831).

Install argon2 on Windows:

    pip install argon2_cffi

install cryptography module:

    pip install cryptography

Install spacy:

    pip install spacy

Install ChatGPT API:

    pip install openai

Install pyyaml:

    pip install pyyaml

Install language models (see https://spacy.io/usage/models#languages):

    python -m spacy download en_core_web_sm
    python -m spacy download fr_core_news_sm
    python -m spacy download es_core_news_sm


