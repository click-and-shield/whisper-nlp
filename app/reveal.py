# Usage:
#   python -u reveal.py --verbose secret-key ../tests/data/haystack.txt message.txt

import argparse
import sys
import os

CURRENT_DIR=os.path.dirname(os.path.abspath(__file__))
SEARCH_PATH=os.path.abspath(os.path.join(CURRENT_DIR, os.path.pardir, 'src'))
sys.path.insert(0, SEARCH_PATH)

sys.stdout.reconfigure(encoding='utf-8')

from whisper.revealer import Revealer, RevealerConfig
from whisper.app_exception import AppException

# Parse the command line arguments
parser = argparse.ArgumentParser(description='Reveal a text file hidden within another text file')
parser.add_argument('--verbose',
                    dest='verbose_flag',
                    action='store_true',
                    help='activate verbose output')
parser.add_argument('secret_key',
                    type=str,
                    help='the secret key used to hide the text file')
parser.add_argument('haystack',
                    type=str,
                    help='path to the text file used as hiding place (the haystack, or stegano-object)')
parser.add_argument('output',
                    type=str,
                    help='path to the output file')

args = parser.parse_args()
verbose_flag: bool = args.verbose_flag
secret_key: str = args.secret_key
haystack_path: str = args.haystack
output_path: str = args.output

if verbose_flag:
    print('haystack (or stegano-object):   "{}"'.format(haystack_path))
    print('output:                         "{}"'.format(output_path))
    print('secret key:                     "{}"\n'.format(secret_key))


config = RevealerConfig(
    language_code='fr',
    length_encoding=16,
    haystack_path=str(haystack_path),
    output_path=str(output_path),
    secret_key=secret_key,
    overwrite=True,
    verbose=False
)
revealer = Revealer(config)
try:
    for sentence in revealer.reveal():
        print(sentence)
except AppException as e:
    print(e)
    print("The secret key is probably wrong, or the haystack has been corrupted.")
except Exception as e:
    print(e)
    print("An unexpected error occurred during the reveal process.")
