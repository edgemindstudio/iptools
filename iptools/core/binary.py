# iptools/core/binary.py

"""
iptools.core.binary
===================

Pure, dependency-light helpers for binary/decimal conversions.

What this module provides
-------------------------
- Octet (IPv4 byte) converters:
    * octet_dec_to_bin(0..255) -> "########" (8 bits)
    * octet_bin_to_dec("########") -> 0..255

- General decimal/binary converters (arbitrary length):
    * any_dec_to_bin(n: int, width: Optional[int]) -> str
      - width (if provided) left-pads with zeros
    * any_bin_to_dec(b: str) -> int
      - accepts strings containing separators/spaces; we strip non 0/1

- Hextet (IPv6 16-bit group) converters:
    * hextet_hex_to_bin("0".."ffff") -> 16-bit binary string
    * hextet_bin_to_hex("################") -> "0000".."ffff"

All functions are *pure* (no printing / I/O) and raise ValueError on invalid input.
"""

from __future__ import annotations

from typing import Optional
from .utils import clean_bin


# ---------------------------------------------------------------------------
# Octet helpers (IPv4 byte)
# ---------------------------------------------------------------------------

def octet_dec_to_bin(n: int) -> str:
    """
    Convert a decimal octet (0..255) to an 8-bit binary string.

    Example:
        >>> octet_dec_to_bin(192)
        '11000000'
    """
    if not (0 <= n <= 255):
        raise ValueError("Octet must be in range 0..255")
    return format(n, "08b")


def octet_bin_to_dec(b: str) -> int:
    """
    Convert an 8-bit binary string to a decimal octet (0..255).

    Non-binary separators (spaces, dots, colons, underscores) are ignored.

    Example:
        >>> octet_bin_to_dec("11000000")
        192
        >>> octet_bin_to_dec("1100 0000")
        192
    """
    b = clean_bin(b)
    if len(b) != 8:
        raise ValueError("Binary octet must be exactly 8 bits")
    return int(b, 2)


# ---------------------------------------------------------------------------
# General decimal ↔ binary (arbitrary width)
# ---------------------------------------------------------------------------

def any_dec_to_bin(n: int, width: Optional[int] = None) -> str:
    """
    Convert a non-negative integer to a binary string (no '0b' prefix).

    Args:
        n: Non-negative integer.
        width: Optional zero-padding width (>= 0). If provided, the result is
               left-padded with zeros to exactly `width` bits.

    Examples:
        >>> any_dec_to_bin(37)
        '100101'
        >>> any_dec_to_bin(37, width=8)
        '00100101'
    """
    if n < 0:
        raise ValueError("Only non-negative integers supported")
    s = format(n, "b")
    if width is not None:
        if width < 0:
            raise ValueError("width must be >= 0")
        s = s.zfill(width)
    return s


def any_bin_to_dec(b: str) -> int:
    """
    Convert a binary string of any length to a decimal integer.

    Non-binary separators (spaces, dots, colons, underscores) are ignored.

    Example:
        >>> any_bin_to_dec("100101")
        37
        >>> any_bin_to_dec("0010 0101")
        37
    """
    b = clean_bin(b)
    if not b:
        raise ValueError("Binary input must contain at least one 0/1")
    return int(b, 2)


# ---------------------------------------------------------------------------
# Hextet helpers (IPv6 16-bit group)
# ---------------------------------------------------------------------------

def hextet_hex_to_bin(h: str) -> str:
    """
    Convert a hex hextet (1..4 hex chars) to a 16-bit binary string.

    Accepts optional '0x'/'0X' prefix and mixed case.
    Convert a hex hextet (1..4 hex chars) to a 16-bit binary string.

    Accepts optional '0x' prefix and mixed case.

        Examples:
            >>> hextet_hex_to_bin("f")
            '0000000000001111'
            >>> hextet_hex_to_bin("f0f0")
            '1111000011110000'
            >>> hextet_hex_to_bin("0x002a")
            '0000000000101010'
        """

    if h is None:
        raise ValueError("Hextet must be 1..4 hex chars [0-9a-f]")
    s = h.strip()
    # Remove only the exact '0x' prefix, not all leading 0/x characters.
    if s.lower().startswith("0x"):
        s = s[2:]
    s = s.lower()
    if not s or len(s) > 4 or any(c not in "0123456789abcdef" for c in s):
        raise ValueError("Hextet must be 1..4 hex chars [0-9a-f]")
    return format(int(s, 16), "016b")


def hextet_bin_to_hex(b: str) -> str:
    """
    Convert a 16-bit binary string to a zero-padded 4-char hex string (lowercase).

    Example:
        >>> hextet_bin_to_hex("1111000011110000")
        'f0f0'
    """
    b = clean_bin(b)
    if len(b) != 16:
        raise ValueError("Binary hextet must be exactly 16 bits")
    return format(int(b, 2), "04x")


__all__ = [
    # octet
    "octet_dec_to_bin",
    "octet_bin_to_dec",
    # general
    "any_dec_to_bin",
    "any_bin_to_dec",
    # hextet
    "hextet_hex_to_bin",
    "hextet_bin_to_hex",
]

