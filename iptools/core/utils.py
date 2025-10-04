# iptools/core/__utils__.py

"""
iptools.core.utils
==================

Small, pure helper functions shared by core modules.
No printing, no I/O — just string utilities used across IPv4/IPv6 logic
and the render layer.
"""

from __future__ import annotations
import re
from typing import Iterable, Sequence


def clean_bin(s: str) -> str:
    """
    Keep only '0' and '1' characters so callers can accept user-friendly
    inputs like dotted/colon/space-separated binary.

    Example:
        "11000000.10101000 00000001:00000001"
        -> "11000000101010000000000100000001"
    """
    return re.sub(r"[^01]", "", s)


def group_bits(s: str, size: int, sep: str) -> str:
    """
    Group a bitstring into fixed-size chunks separated by `sep`.

    Example:
        group_bits("11000000101010000000000100000001", 8, ".")
        -> "11000000.10101000.00000001.00000001"
    """
    if size <= 0:
        raise ValueError("size must be a positive integer")
    return sep.join(s[i:i + size] for i in range(0, len(s), size))


def left_align_table(rows: Iterable[Sequence[object]], sep: str = "  ") -> str:
    """
    Render a simple left-aligned table from an iterable of rows.
    The first row is treated as the header by convention (no special styling).

    Args:
        rows: Iterable of sequences; each inner sequence is a row.
        sep:  Column separator string (default: two spaces).

    Returns:
        Multiline string with columns padded to their max width.

    Example:
        rows = [
            ["Prefix", "Mask", "Usable"],
            ["/24", "255.255.255.0", "254"],
        ]
        -> "Prefix  Mask             Usable\\n/24     255.255.255.0  254"
    """
    rows_list = [[str(cell) for cell in row] for row in rows]
    if not rows_list:
        return ""
    num_cols = len(rows_list[0])
    if any(len(r) != num_cols for r in rows_list):
        raise ValueError("All rows must have the same number of columns")

    widths = [max(len(r[c]) for r in rows_list) for c in range(num_cols)]
    lines = []
    for r in rows_list:
        parts = [r[c].ljust(widths[c]) for c in range(num_cols)]
        lines.append(sep.join(parts))
    return "\n".join(lines)


__all__ = ["clean_bin", "group_bits", "left_align_table"]

