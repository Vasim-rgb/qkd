"""
CLI entry for the BB84 QKD demo suite.
"""
from __future__ import annotations
import argparse
from qkd.demo import (
    demo_key_exchange,
    demo_direct_bb84_misuse,
    plot_qber_vs_eve_probability,
)

def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description="BB84 QKD demos: key exchange, misuse example, and QBER plots."
    )
    sub = p.add_subparsers(dest="cmd", required=True)

    # key-exchange
    k = sub.add_parser("key-exchange", help="Run a BB84 key exchange + OTP demo.")
    k.add_argument("-n", "--num-qubits", type=int, default=100, help="Number of raw BB84 qubits.")
    k.add_argument("--seed", type=int, default=84, help="RNG seed for reproducibility.")
    k.add_argument("--eve", type=float, default=0.0, help="Eve intercept-resend probability [0..1].")
    k.add_argument("--msg", type=str, default="HELLO QUANTUM", help="Message to encrypt via OTP demo.")

    # misuse
    m = sub.add_parser("misuse", help="Show why sending plaintext bits directly via raw BB84 fails.")
    m.add_argument("--text", type=str, default="HI", help="Short text to (incorrectly) send directly.")

    # qber curve
    q = sub.add_parser("qber-curve", help="Plot QBER vs Eve intercept probability.")
    q.add_argument("--points", type=int, default=11, help="Number of points from 0 to 1 inclusive.")

    return p

def main() -> None:
    args = build_parser().parse_args()
    if args.cmd == "key-exchange":
        demo_key_exchange(n=args.num_qubits, seed=args.seed, eve_prob=args.eve, message=args.msg)
    elif args.cmd == "misuse":
        demo_direct_bb84_misuse(text=args.text)
    elif args.cmd == "qber-curve":
        plot_qber_vs_eve_probability(num_points=args.points)
    else:
        raise SystemExit("Unknown command")

if __name__ == "__main__":
    main()