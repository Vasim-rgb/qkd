from flask import Flask, render_template, request, redirect, url_for, session, flash
from qkd.bb84d import run_bb84, sift_key, qber,sift_bob_bits
from typing import List
import os

app = Flask(__name__)
# For sessions. In production, load from an env var/secure secret manager.
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "dev-secret-change-me")

# ------------------------
# Helpers (classical OTP)
# ------------------------
def text_to_bits(s: str, encoding: str = "utf-8") -> str:
    b = s.encode(encoding)
    return "".join(f"{byte:08b}" for byte in b)

def bits_to_text(bits: str, encoding: str = "utf-8") -> str:
    if not bits:
        return ""
    cut = len(bits) - (len(bits) % 8)
    bits = bits[:cut]
    data = bytes(int(bits[i:i+8], 2) for i in range(0, len(bits), 8))
    return data.decode(encoding, errors="replace")

def xor_bits(a: str, b: str) -> str:
    return "".join("1" if x != y else "0" for x, y in zip(a, b))

def repeat_to_length(key: str, n: int) -> str:
    if not key:
        return ""
    times = (n + len(key) - 1) // len(key)
    return (key * times)[:n]

# ------------------------
# Routes
# ------------------------
@app.route("/", methods=["GET"])
def home():
    """
    Landing page: if valid keys with QBER < 50% exist, show chat panel.
    Otherwise show the BB84 distribution panel.
    """
    a_key = session.get("sifted_alice_key")
    b_key = session.get("sifted_bob_key")
    last_qber = session.get("qber")
    eve_flag = session.get("eve_present")
    result = session.get("last_result")
    chat = session.get("chat", [])

    can_chat = (
        bool(a_key) and bool(b_key) 
        and last_qber is not None 
        and last_qber < 0.5
    )

    return render_template(
        "index.html",
        can_chat=can_chat,
        alice_key=a_key,
        bob_key=b_key,
        last_qber=last_qber,
        eve_flag=eve_flag,
        result=result,
        chat=chat
    )

@app.route("/distribute", methods=["POST"])
def distribute():
    """
    Run BB84 once. If QBER >= 50%, tell user to retry. If < 50%, enable chat.
    """
    try:
        num_qubits = int(request.form.get("num_qubits", "64"))
    except ValueError:
        num_qubits = 64

    eve_present = (request.form.get("eve") == "on")
    eve_prob = 1.00 if eve_present else 0.0

    # Run BB84
    alice_bits, alice_bases, bob_bases, bob_bits,decoy_flags = run_bb84(
        num_qubits=num_qubits,
        eve_intercept_prob=eve_prob
    )
    a_signal_key, kept_signal, kept_decoy= sift_key(alice_bits, alice_bases, bob_bits, bob_bases, decoy_flags)
    b_signal_key = sift_bob_bits(bob_bits, kept_signal)
    err = qber(a_signal_key, b_signal_key)

    session["last_result"] = {
        "num_qubits": num_qubits,
        "eve": eve_present,
        "qber_pct": f"{err*100:.2f}%",
        "alice_bits": alice_bits,
        "alice_bases": alice_bases,
        "bob_bases": bob_bases,
        "bob_bits": bob_bits,
        "sifted_key_alice": a_signal_key,
        "sifted_key_bob": b_signal_key,
    }
    session["eve_present"] = eve_present
    session["qber"] = float(err)

    if err >= 0.5:
        # Too noisy → ask to retry
        session.pop("sifted_alice_key", None)
        session.pop("sifted_bob_key", None)
        flash("QBER ≥ 50%. Eve’s impact/noise too high — please re-run BB84.", "warn")
        return redirect(url_for("home"))
    else:
        # Success → store keys to enable chat
        session["sifted_alice_key"] = a_signal_key
        session["sifted_bob_key"] = b_signal_key
        flash("Key successfully distributed! You can now chat securely (demo).", "ok")
        return redirect(url_for("home"))

@app.route("/send", methods=["POST"])
def send():
    """
    Send a chat message from Alice to Bob using OTP-style XOR with the
    established key. The key is repeated to the message length (demo only).
    """
    a_key = session.get("sifted_alice_key")
    b_key = session.get("sifted_bob_key")
    last_qber = session.get("qber")
    if not a_key or not b_key or last_qber is None or last_qber >= 0.5:
        flash("No valid key available. Please run BB84 first.", "warn")
        return redirect(url_for("home"))

    message = request.form.get("message", "").strip()
    if not message:
        flash("Type a message to send.", "warn")
        return redirect(url_for("home"))

    # Encrypt → Decrypt (simulate Bob’s recovery)
    m_bits = text_to_bits(message)
    key_for_msg = repeat_to_length(a_key, len(m_bits))
    key_for_recover = repeat_to_length(b_key, len(m_bits))
    if not key_for_msg:
        flash("Key is empty. Re-run BB84.", "warn")
        return redirect(url_for("home"))

    cipher_bits = xor_bits(m_bits, key_for_msg)
    recovered_bits = xor_bits(cipher_bits, key_for_msg)
    recovered_text = bits_to_text(recovered_bits)

    chat = session.get("chat", [])
    chat.append({
        "from": "Alice",
        "plaintext": message,
        "plaintext_bits": m_bits,
        "key_used": key_for_msg,
        "cipher_bits": cipher_bits,
        "recovered_bits": recovered_bits,
        "recovered_text": recovered_text
    })
    session["chat"] = chat
    flash("Message sent (encrypted) and recovered by Bob.", "ok")
    return redirect(url_for("home"))

@app.route("/reset", methods=["POST"])
def reset():
    """
    Clear session and start over.
    """
    session.clear()
    flash("Session reset.", "ok")
    return redirect(url_for("home"))

if __name__ == "__main__":
    app.run(debug=True)