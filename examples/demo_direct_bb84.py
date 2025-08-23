# Show why raw BB84 fails to directly send messages
from qkd.demo import demo_direct_bb84_misuse

if __name__ == "__main__":
    demo_direct_bb84_misuse(text="HI")