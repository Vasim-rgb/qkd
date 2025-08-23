# Unit tests for OTP
from qkd.otp import xor_bits, text_to_bits, bits_to_text

def test_xor_roundtrip_ascii():
    msg = "HELLO"
    m = text_to_bits(msg)
    key = "01" * (len(m)//2 + 1)
    cipher = xor_bits(m, key)
    plain = xor_bits(cipher, key)
    out = bits_to_text(plain)
    assert out.startswith("HELLO")