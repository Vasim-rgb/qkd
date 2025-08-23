# Full pipeline tests
from qkd.bb84 import run_bb84, sift_key, sift_bob_bits, qber
from qkd.otp import xor_bits, text_to_bits, bits_to_text, repeat_to_length

def test_end_to_end_small():
    msg = "HI"
    n = 64
    a_bits, a_bases, b_bases, b_bits = run_bb84(n, seed=42, eve_intercept_prob=0.0)
    key_a, keep = sift_key(a_bits, a_bases, b_bits, b_bases)
    key_b = sift_bob_bits(b_bits, keep)
    assert qber(key_a, key_b) == 0.0

    m_bits = text_to_bits(msg)
    key_for_msg = repeat_to_length(key_a, len(m_bits))
    cipher = xor_bits(m_bits, key_for_msg)
    plain = xor_bits(cipher, key_for_msg)
    assert bits_to_text(plain).startswith("HI")