# privacy_amplification.py
import hashlib

def privacy_amplification(key: str, final_length: int) -> str:
    """
    Compress key to a secure length using SHA-256 (universal hash family proxy).
    """
    if not key or final_length <= 0:
        return ""
    # Convert bitstring -> bytes
    key_bytes = int(key, 2).to_bytes((len(key) + 7) // 8, byteorder="big")
    digest = hashlib.sha256(key_bytes).digest()
    digest_bits = ''.join(f"{byte:08b}" for byte in digest)
    # If need longer than 256 bits, iterate hash chaining (rare for demos)
    out = []
    while len(''.join(out)) < final_length:
        out.append(digest_bits)
        digest = hashlib.sha256(digest).digest()
        digest_bits = ''.join(f"{byte:08b}" for byte in digest)
    return ''.join(out)[:final_length]