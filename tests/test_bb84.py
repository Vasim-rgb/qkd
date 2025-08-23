# Unit tests for BB84
from qkd.bb84 import run_bb84, sift_key, sift_bob_bits, qber

def test_qber_zero_when_no_eve_and_same_bases():
    # Force same bases by copying Bob's = Alice's
    n = 64
    ab, aB, bB, b = run_bb84(n, seed=123, eve_intercept_prob=0.0)
    # overwrite to identical bases so sifting keeps all & bits match
    bB = aB
    key_a, keep = sift_key(ab, aB, b, bB)
    key_b = sift_bob_bits(b, keep)
    assert qber(key_a, key_b) == 0.0

def test_sift_nonempty():
    ab, aB, bB, b = run_bb84(64, seed=1, eve_intercept_prob=0.0)
    key_a, keep = sift_key(ab, aB, b, bB)
    assert len(key_a) == len(keep) >= 1