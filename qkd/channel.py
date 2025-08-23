# Simulate quantum channel (add Eve intercept-resend here)
from __future__ import annotations
import random

def transmit_through_channel(
    *,
    alice_bits: str,
    alice_bases: str,
    bob_bases: str,
    eve_intercept_prob: float = 0.0,
    rng: random.Random | None = None,
) -> str:
    """
    Classical BB84 channel model with optional Eve (intercept-resend).

    Model:
      - With probability 'eve_intercept_prob', Eve chooses a random basis,
        measures (if wrong basis -> random bit), and resends that basis+bit.
      - Bob measures in his own basis: if basis matches the (possibly Eve’s)
        sent basis -> he gets that bit; else -> random bit.

    Returns Bob's raw bitstring (length == len(alice_bits)).
    """
    r = rng or random
    n = len(alice_bits)
    out = []

    for i in range(n):
        a_bit = alice_bits[i]
        a_bas = alice_bases[i]  # '0' -> Z, '1' -> X

        # Eve step (maybe)
        if r.random() < eve_intercept_prob:
            e_bas = '1' if r.getrandbits(1) else '0'
            if e_bas == a_bas:
                e_bit = a_bit
            else:
                e_bit = '1' if r.getrandbits(1) else '0'
            tx_bit, tx_bas = e_bit, e_bas
        else:
            tx_bit, tx_bas = a_bit, a_bas

        # Bob’s measurement
        b_bas = bob_bases[i]
        if b_bas == tx_bas:
            b_bit = tx_bit
        else:
            b_bit = '1' if r.getrandbits(1) else '0'
        out.append(b_bit)

    return ''.join(out)