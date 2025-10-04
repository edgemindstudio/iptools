# iptools/__init__.py

"""
iptools
=======

Lightweight utilities for IP address conversion and subnet math with
a clean CLI and a reusable core library.

Public API (re-exported for convenience)
----------------------------------------
- IPv4:
    summarize_ipv4(ip, ip_bin, mask, prefix) -> IPv4Summary
    IPv4Summary (dataclass)
- IPv6:
    summarize_ipv6(ip, ip_bin, prefix) -> IPv6Summary
    IPv6Summary (dataclass)
- Binary/decimal helpers:
    any_dec_to_bin(n, width=None) -> str
    any_bin_to_dec(bits) -> int
    octet_dec_to_bin(n) -> "########"
    octet_bin_to_dec("########") -> int

Notes
-----
This package keeps pure logic in `iptools.core.*` and uses a thin CLI layer to
wire arguments to those functions, making it easy to import into other tools.
"""

from __future__ import annotations

__all__ = [
    # IPv4
    "summarize_ipv4",
    "IPv4Summary",
    # IPv6
    "summarize_ipv6",
    "IPv6Summary",
    # Binary helpers
    "any_dec_to_bin",
    "any_bin_to_dec",
    "octet_dec_to_bin",
    "octet_bin_to_dec",
    # Version
    "__version__",
]

# ---------------------------------------------------------------------------
# Version
# ---------------------------------------------------------------------------

__version__ = "0.1.0"

# ---------------------------------------------------------------------------
# Re-exports
# ---------------------------------------------------------------------------

# IPv4
from .core.ipv4 import summarize as summarize_ipv4, IPv4Summary

# IPv6
from .core.ipv6 import summarize as summarize_ipv6, IPv6Summary

# Binary/decimal helpers
from .core.binary import (
    any_dec_to_bin,
    any_bin_to_dec,
    octet_dec_to_bin,
    octet_bin_to_dec,
)
