# Demonstration code: secure vs insecure communication
from __future__ import annotations
import random
from typing import List
import matplotlib.pyplot as plt

from .bb84 import run_bb84, sift_key, sift_bob_bits, qber
from .otp import xor_bits, text_to_bits, bits_to_text, repeat_to_length
from .utils import rand_bits

def demo_key_exchange(*, n: int = 100, seed: int = 84, eve_prob: float = 0.0, message: str = "HELLO QUANTUM") -> None:
    """
    Full flow:
      1) Run BB84 (with optional Eve)
      2) Sift to shared key
      3) Compute QBER
      4) OTP-style XOR demo with repeated key (illustrative only)
    """
    alice_bits, alice_bases, bob_bases, bob_bits = run_bb84(
        n, seed=seed, eve_intercept_prob=eve_prob
    )

    key_a, keep = sift_key(alice_bits, alice_bases, bob_bits, bob_bases)
    key_b_bits = sift_bob_bits(bob_bits, keep)
    est_qber = qber(key_a, key_b_bits)

    print("Kept indices sample:", keep[:30], "..." if len(keep) > 30 else "")
    print("Sifted key (Alice):", key_a)
    print("Sifted key (Bob)  :", key_b_bits)
    print(f"Estimated QBER: {est_qber:.2%} (Eve={eve_prob})")

    # OTP demo (repeat key to message length — not secure; demo only)
    m_bits = text_to_bits(message)
    if not key_a:
        raise ValueError("Empty sifted key. Increase n or change seed.")
    key_for_msg = repeat_to_length(key_a, len(m_bits))
    cipher_bits = xor_bits(m_bits, key_for_msg)
    recovered_bits = xor_bits(cipher_bits, key_for_msg)
    recovered_text = bits_to_text(recovered_bits)

    print("\nMessage:", message)
    print("Cipher bits:", cipher_bits[:64] + ("..." if len(cipher_bits) > 64 else ""))
    print("Decrypted:", recovered_text)

def demo_direct_bb84_misuse(*, text: str = "HI") -> None:
    """
    Show that sending plaintext bits directly through raw BB84 (no sifting)
    corrupts the message due to random bases.
    """
    bad_bits = text_to_bits(text)
    n = len(bad_bits)

    # Misuse: treat message bits as Alice bits directly, with random bases
    alice_bits_bad = bad_bits
    alice_bases_bad = rand_bits(n)
    bob_bases_bad   = rand_bits(n)

    # No Eve (the misuse alone is enough to break decoding)
    rng_seed = 84
    r = random.Random(rng_seed)

    # Emulate the channel (no Eve)
    bob_bits_bad = []
    for ab, aB, bB in zip(alice_bits_bad, alice_bases_bad, bob_bases_bad):
        if aB == bB:
            bob_bits_bad.append(ab)
        else:
            bob_bits_bad.append('1' if r.getrandbits(1) else '0')
    bob_bits_bad = ''.join(bob_bits_bad)

    decoded_wrong = bits_to_text(bob_bits_bad)

    print("Original text:", text)
    print("Original bits:", bad_bits)
    print("Bob raw bits :", bob_bits_bad)
    print("Decoded text :", decoded_wrong, "<-- garbage (bases mismatched)")

def plot_qber_vs_eve_probability(*, num_points: int = 11, n: int = 200, seed: int = 84) -> None:
    """
    Sweep Eve intercept probability in [0,1] and plot QBER after sifting.
    """
    probs = [i/(num_points-1) for i in range(num_points)]
    qbers: List[float] = []

    for p in probs:
        alice_bits, alice_bases, bob_bases, bob_bits = run_bb84(n, seed=seed, eve_intercept_prob=p)
        key_a, keep = sift_key(alice_bits, alice_bases, bob_bits, bob_bases)
        key_b = sift_bob_bits(bob_bits, keep)
        qbers.append(qber(key_a, key_b))

    plt.plot(probs, qbers, marker="o")
    plt.title("QBER vs Eve Intercept-Resend Probability")
    plt.xlabel("Eve intercept probability")
    plt.ylabel("QBER on sifted bits")
    plt.grid(True)
    plt.show()