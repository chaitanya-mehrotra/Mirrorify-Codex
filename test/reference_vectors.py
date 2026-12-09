"""Write plaintext, key and expected ciphertext as hex, verified by OpenSSL."""

import argparse
from pathlib import Path
import random
import subprocess

FIPS = (
    "00112233445566778899aabbccddeeff",
    "000102030405060708090a0b0c0d0e0f",
    "69c4e0d86a7b0430d8cdb78070b4c55a",
)
NIST_KEY = "2b7e151628aed2a6abf7158809cf4f3c"
KNOWN = [
    FIPS,
    ("6bc1bee22e409f96e93d7e117393172a", NIST_KEY, "3ad77bb40d7a3660a89ecaf32466ef97"),
    ("ae2d8a571e03ac9c9eb76fac45af8e51", NIST_KEY, "f5d3d58503b9699de785895a96fdbaaf"),
    ("00" * 16, "00" * 16, "66e94bd4ef8a2c3b884cfa59ca342b2e"),
]


def aes(block, key, decrypt=False):
    command = ["openssl", "enc", "-aes-128-ecb", "-nopad", "-nosalt", "-K", key]
    if decrypt:
        command.append("-d")
    return subprocess.run(command, input=bytes.fromhex(block), capture_output=True, check=True).stdout.hex()


def vectors():
    rng = random.Random(128)
    cases = [(p, k) for p, k, _ in KNOWN]
    cases += [("ff" * 16, "ff" * 16), (FIPS[0], "ff" * 16)]
    cases += [(rng.randbytes(16).hex(), rng.randbytes(16).hex()) for _ in range(20)]
    for index, (plain, key) in enumerate(cases):
        cipher = aes(plain, key)
        if index < len(KNOWN) and cipher != KNOWN[index][2]:
            raise ValueError(f"OpenSSL failed known-answer case {index + 1}")
        if aes(cipher, key, decrypt=True) != plain:
            raise ValueError(f"OpenSSL failed round-trip case {index + 1}")
        yield plain, key, cipher


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.write_text("".join(" ".join(row) + "\n" for row in vectors()), encoding="ascii")
