# Implement BB84 protocol logic here
from __future__ import annotations
import random
from typing import List, Tuple
from .channel import transmit_through_channel
from .utils import rand_bits

def run_bb84(
    num_qubits: int,
    *,
    seed: int | None = None,
    eve_intercept_prob: float = 0.0,
) -> Tuple[str, str, str, str]:
    """
    Execute a BB84 round:
      - Sample Alice bits/bases and Bob bases
      - Send over channel with optional Eve
      - Return (alice_bits, alice_bases, bob_bases, bob_bits)

    This is a compact, classical simulator mirroring the notebook behavior.
    """
    rng = random.Random(seed) if seed is not None else random
    alice_bits = rand_bits(num_qubits, rng=rng)
    alice_bases = rand_bits(num_qubits, rng=rng)  # 0=Z, 1=X
    bob_bases   = rand_bits(num_qubits, rng=rng)

    bob_bits = transmit_through_channel(
        alice_bits=alice_bits,
        alice_bases=alice_bases,
        bob_bases=bob_bases,
        eve_intercept_prob=eve_intercept_prob,
        rng=rng,
    )
    return alice_bits, alice_bases, bob_bases, bob_bits

def sift_key(
    alice_bits: str,
    alice_bases: str,
    bob_bits: str,
    bob_bases: str,
) -> Tuple[str, List[int]]:
    """
    Keep only positions where Alice and Bob chose the same basis.
    Returns (sifted_key_from_alice_bits, kept_indices).
    """
    keep = [i for i, (a, b) in enumerate(zip(alice_bases, bob_bases)) if a == b]
    key = ''.join(alice_bits[i] for i in keep)
    return key, keep

def sift_bob_bits(bob_bits: str, keep: List[int]) -> str:
    return ''.join(bob_bits[i] for i in keep)

def qber(a_kept: str, b_kept: str) -> float:
    if not a_kept:
        return 0.0
    errors = sum(1 for a, b in zip(a_kept, b_kept) if a != b)
    return errors / len(a_kept)

# Convenience alias, matching the notebook
def rand_bits(n: int, *, rng: random.Random | None = None) -> str:  # re-export
    from .utils import rand_bits as _rb
    return _rb(n, rng=rng)