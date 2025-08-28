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
    decoy_prob: float = 0.3,  # probability of choosing a decoy state
) -> Tuple[str, str, str, str, str]:
    """
    Execute a BB84 round with decoy states:
      - Sample Alice bits/bases and Bob bases
      - Alice also decides which qubits are decoy
      - Send over channel with optional Eve
      - Return (alice_bits, alice_bases, bob_bases, bob_bits, decoy_flags)
    """
    rng = random.Random(seed) if seed is not None else random
    alice_bits = rand_bits(num_qubits, rng=rng)
    alice_bases = rand_bits(num_qubits, rng=rng)  # 0=Z, 1=X
    bob_bases   = rand_bits(num_qubits, rng=rng)

    # Generate decoy flags (S=signal, D=decoy)
    decoy_flags = ''.join('D' if rng.random() < decoy_prob else 'S'
                          for _ in range(num_qubits))

    bob_bits = transmit_through_channel(
        alice_bits=alice_bits,
        alice_bases=alice_bases,
        bob_bases=bob_bases,
        eve_intercept_prob=eve_intercept_prob,
        rng=rng,
    )
    return alice_bits, alice_bases, bob_bases, bob_bits, decoy_flags
def sift_key(
    alice_bits: str,
    alice_bases: str,
    bob_bits: str,
    bob_bases: str,
    decoy_flags: str,
) -> Tuple[str, str, list[int], list[int]]:
    """
    Sift key considering decoy states.
    Returns:
      - alice_signal_key
      - bob_signal_key
      - kept_signal_indices
      - kept_decoy_indices
    """
    kept_signal, kept_decoy = [], []
    for i, (a_bas, b_bas, flag) in enumerate(zip(alice_bases, bob_bases, decoy_flags)):
        if a_bas == b_bas:
            if flag == 'S':
                kept_signal.append(i)
            else:
                kept_decoy.append(i)

    a_signal_key = ''.join(alice_bits[i] for i in kept_signal)
    #b_signal_key = ''.join(bob_bits[i] for i in kept_signal)

    return a_signal_key,  kept_signal, kept_decoy
def sift_bob_bits(bob_bits: str, keep: List[int]) -> str:
    return ''.join(bob_bits[i] for i in keep)
# def qber(a_bits: str, b_bits: str, indices: list[int]) -> float:
#     if not indices:
#         return 0.0
#     errors = sum(1 for i in indices if a_bits[i] != b_bits[i])
#     return errors / len(indices)

def qber(a_kept: str, b_kept: str) -> float:
    if not a_kept:
        return 0.0
    errors = sum(1 for a, b in zip(a_kept, b_kept) if a != b)
    return errors / len(a_kept)