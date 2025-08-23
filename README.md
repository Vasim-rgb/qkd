# BB84 Project (Modular)

This project demonstrates the *BB84* quantum key distribution protocol with:
- A clean, classical *simulator* of BB84 + *Eve intercept–resend*.
- *Sifting, **QBER* computation, and a *QBER vs Eve probability* plot.
- A small *OTP demo* that uses the extracted key (repeating the key is only for illustration).

> The simulator mirrors the notebook you provided. Circuits/Qiskit are optional; the channel model is classical for clarity and speed.

## Quickstart

```bash
python -m venv .venv && . .venv/bin/activate   # or .venv\Scripts\activate on Windows
pip install -r requirements.txt
python app.py key-exchange --num-qubits 100 --seed 84 --eve 0.0 --msg "HELLO QUANTUM"
python app.py misuse
python app.py qber-curve --points 11