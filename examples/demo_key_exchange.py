# Show correct key exchange + OTP usage
from qkd.demo import demo_key_exchange, plot_qber_vs_eve_probability

if __name__ == "__main__":
    # Run a key exchange (no Eve) and then show a QBER curve sweep.
    demo_key_exchange(n=100, seed=84, eve_prob=0.0, message="HELLO QUANTUM")
    plot_qber_vs_eve_probability(num_points=11, n=200, seed=84)