from typing import Tuple, cast
import hashlib
from argon2.low_level import hash_secret_raw, Type
from .types import Byte

ALGORITHMS: list[str] = ['md5', 'sha224', 'sha256', 'sha384', 'sha512', 'sha512_224', 'sha512_256', 'sha3_224', 'sha3_256', 'sha3_384', 'sha3_512']
ALGORITHMS_LEN: int = len(ALGORITHMS)

class Hasher:

    @staticmethod
    def get_algo_name(index: Byte) -> str:
        return ALGORITHMS[cast(int, index) % ALGORITHMS_LEN]

    @staticmethod
    def hash(algo: str, data: str) -> bytes:
        h: bytes = hashlib.new(algo, data.encode()).digest()
        key: bytes = hash_secret_raw(
            secret=h,
            salt=bytes(1024),
            time_cost=1,
            memory_cost=1024,
            parallelism=1,
            hash_len=32,
            type=Type.ID
        )
        return key

    @staticmethod
    def get_parity(algo: str, data: str, verbose: bool = False) -> Tuple[bytes, int]:
        h = Hasher.hash(algo, data)
        p: int = sum(c for c in h) % 2
        if verbose:
            print('%-10s: %s -> %d' %(algo, h.hex(), p))
        return h, p
