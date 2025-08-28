# Unit tests for OTP
from __future__ import annotations
# from qkd.otp import xor_bits, text_to_bits, bits_to_text

# Helper functions: bit/ASCII conversions, random bits

import random
from math import ceil

def rand_bits(n: int, *, rng: random.Random | None = None) -> str:
    r = rng or random
    return ''.join('1' if r.getrandbits(1) else '0' for _ in range(n))

def xor_bits(a: str, b: str) -> str:
    # Zip truncates to shortest; callers should size properly.
    return ''.join('1' if x != y else '0' for x, y in zip(a, b))

def repeat_to_length(key: str, n: int) -> str:
    if not key:
        return ""
    times = ceil(n / len(key))
    return (key * times)[:n]

def text_to_bits(s: str, encoding: str = "utf-8") -> str:
    data = s.encode(encoding)
    return ''.join(f"{byte:08b}" for byte in data)

def bits_to_text(b: str, encoding: str = "utf-8") -> str:
    cut = len(b) - (len(b) % 8)
    by = bytes(int(b[i:i+8], 2) for i in range(0, cut, 8))
    return by.decode(encoding, errors="replace")

def test_xor_roundtrip_ascii():
    msg = "HELLO"
    m = text_to_bits(msg)
    key = "01" * (len(m)//2 + 1)
    cipher = xor_bits(m, key)
    plain = xor_bits(cipher, key)
    out = bits_to_text(plain)
    print(f"msg: {msg}, m: {m}, key: {key}, cipher: {cipher}, plain: {plain}, out: {out}")
    assert out.startswith("HELLO")

test_xor_roundtrip_ascii()