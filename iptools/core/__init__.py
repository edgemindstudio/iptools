# iptools/core/__init__.py

"""
iptools.core
============

Public API for the core (pure-logic) layer.

This module re-exports the most commonly used functions and dataclasses from
the submodules so callers can do:

    from iptools.core import summarize_ipv4, octet_dec_to_bin

Design:
- Pure functions only (no printing / I/O).
- IPv4/IPv6 summarize functions return dataclasses that the render layer formats.
- Binary helpers provide octet converters and general decimal ↔ binary utilities.
"""

from __future__ import annotations

# Utils
from .utils import clean_bin, group_bits, left_align_table

# General / octet binary helpers
from .binary import (
    octet_dec_to_bin,
    octet_bin_to_dec,
    any_dec_to_bin,
    any_bin_to_dec,
)

# IPv4
from .ipv4 import (
    IPv4Summary,
    summarize as summarize_ipv4,
    ipv4_to_binary,
    ipv4_from_binary,
    ipv4_mask_to_prefix,
    ipv4_prefix_to_mask,
)

# IPv6
from .ipv6 import (
    IPv6Summary,
    summarize as summarize_ipv6,
    ipv6_to_binary,
    ipv6_from_binary,
    ipv6_mask_from_prefix,
)

__all__ = [
    # utils
    "clean_bin",
    "group_bits",
    "left_align_table",

    # general / octet binary helpers
    "octet_dec_to_bin",
    "octet_bin_to_dec",
    "any_dec_to_bin",
    "any_bin_to_dec",

    # IPv4
    "IPv4Summary",
    "summarize_ipv4",
    "ipv4_to_binary",
    "ipv4_from_binary",
    "ipv4_mask_to_prefix",
    "ipv4_prefix_to_mask",

    # IPv6
    "IPv6Summary",
    "summarize_ipv6",
    "ipv6_to_binary",
    "ipv6_from_binary",
    "ipv6_mask_from_prefix",
]
