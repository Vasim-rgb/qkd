# ldpc.py
"""
This file implements a Cascade-like parity error-correction used in QKD
to reconcile Bob's key to Alice's without revealing the entire key.
It avoids external dependencies (like pyldpc) for robustness.

API exposed:
- error_correction_cascade(alice_key, bob_key, block_size=16, passes=2, seed=None) -> corrected_bob_key
- reconcile_keys(alice_key, bob_key, method='cascade', **kwargs) -> corrected_bob_key
"""

from __future__ import annotations
import random
from typing import List

def _parity(bits: List[str]) -> int:
    return sum(int(b) for b in bits) & 1

def _locate_and_fix_single_error(a_block: List[str], b_block: List[str], global_offset: int, out_bits: List[str]):
    """
    Binary search to locate a single-bit error in the block and flip it in out_bits.
    Assumes there is exactly one error (parity mismatch).
    """
    l, r = 0, len(a_block) - 1
    while l <= r:
        mid = (l + r) // 2
        parity_a = _parity(a_block[l:mid+1])
        parity_b = _parity(b_block[l:mid+1])
        if parity_a != parity_b:
            # Error is in [l, mid]
            if l == mid:
                # Flip bit at global index
                gi = global_offset + mid
                out_bits[gi] = '1' if out_bits[gi] == '0' else '0'
                return
            r = mid
        else:
            # Error is in [mid+1, r]
            l = mid + 1

def error_correction_cascade(
    alice_key: str,
    bob_key: str,
    *,
    block_size: int = 16,
    passes: int = 2,
    seed: int | None = None,
) -> str:
    """
    Simplified Cascade-like reconciliation:
    - Split into blocks, compare parities
    - If mismatch, binary-search to locate and fix a single-bit error
    - Repeat for a few shuffled passes

    Notes:
    - Corrects <=1 error per block per pass. Multiple passes help.
    - This is an educational simplification, not a production Cascade implementation.
    """
    if len(alice_key) != len(bob_key):
        n = min(len(alice_key), len(bob_key))
        alice_key = alice_key[:n]
        bob_key   = bob_key[:n]

    n = len(alice_key)
    a_bits = list(alice_key)
    b_bits = list(bob_key)
    rng = random.Random(seed)

    for p in range(max(1, passes)):
        # Shuffle indices per pass
        indices = list(range(n))
        rng.shuffle(indices)

        # Apply permutation to both sequences
        a_perm = [a_bits[i] for i in indices]
        b_perm = [b_bits[i] for i in indices]

        # Process in blocks
        for start in range(0, n, block_size):
            end = min(start + block_size, n)
            a_block = a_perm[start:end]
            b_block = b_perm[start:end]

            if _parity(a_block) != _parity(b_block):
                # locate + fix 1-bit error in permuted coordinates
                # fix in b_perm first
                _locate_and_fix_single_error(a_block, b_block, start, b_perm)

        # Unpermute back to original order for next pass
        # Build inverse permutation
        inv = [0] * n
        for pos, idx in enumerate(indices):
            inv[idx] = pos
        b_bits = [b_perm[inv[i]] for i in range(n)]

    return ''.join(b_bits)

def reconcile_keys(
    alice_key: str,
    bob_key: str,
    *,
    method: str = "cascade",
    **kwargs
) -> str:
    """
    Wrapper to select reconciliation method. Currently supports:
      - 'cascade' (default)
    """
    method = (method or "cascade").lower()
    if method == "cascade":
        return error_correction_cascade(alice_key, bob_key, **kwargs)
    raise ValueError(f"Unknown reconciliation method: {method}")