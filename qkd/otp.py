# One-time pad encryption/decryption functions
from __future__ import annotations
from .utils import xor_bits as _xor_bits, text_to_bits, bits_to_text, repeat_to_length

def xor_bits(a_bits: str, b_bits: str) -> str:
    return _xor_bits(a_bits, b_bits)

__all__ = ["xor_bits", "text_to_bits", "bits_to_text", "repeat_to_length"]