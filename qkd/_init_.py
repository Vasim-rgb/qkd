"""
qkd package: BB84 utilities, channel model (with Eve), and OTP helpers.
"""

from .bb84 import (
    rand_bits,
    run_bb84,
    sift_key,
    qber,
)
from .channel import transmit_through_channel
from .otp import xor_bits, text_to_bits, bits_to_text, repeat_to_length
from . import utils  # convenience import