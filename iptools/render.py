# iptools/render.py

"""
iptools.render
==============

Presentation/formatting layer.
Turns core dataclass payloads into human-readable, aligned text blocks.

Design
------
- Pure formatting: no business logic here.
- Safe against missing/partial fields (defensive defaults).
- Reusable helper `_columns()` for left-aligned tables.
"""

from __future__ import annotations

from typing import Iterable, Sequence, List

from .core.ipv4 import IPv4Summary
from .core.ipv6 import IPv6Summary


# ---------------------------------------------------------------------------
# Table helper
# ---------------------------------------------------------------------------

def _columns(rows: Iterable[Sequence[object]], sep: str = "  ") -> str:
    """
    Render a simple left-aligned table from rows (first row is header by convention).
    """
    rows_list: List[List[str]] = [[str(c) for c in r] for r in rows]
    if not rows_list:
        return ""
    num_cols = len(rows_list[0])
    if any(len(r) != num_cols for r in rows_list):
        raise ValueError("All rows must have the same number of columns")
    widths = [max(len(r[i]) for r in rows_list) for i in range(num_cols)]
    lines = []
    for r in rows_list:
        parts = [r[i].ljust(widths[i]) for i in range(num_cols)]
        lines.append(sep.join(parts))
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# IPv4
# ---------------------------------------------------------------------------

def render_ipv4(summary: IPv4Summary) -> str:
    """
    Human-readable IPv4 summary including a "Quick Landmarks" table
    when landmark data is present.
    """
    lines: List[str] = []

    # Top summary block
    if summary.ip_dec:
        lines.append(f"IPv4 (decimal):     {summary.ip_dec}")
    if summary.ip_bin:
        lines.append(f"IPv4 (binary):      {summary.ip_bin}")
    if summary.prefix is not None:
        lines.append(f"Mask (/prefix):     /{summary.prefix}")
    if summary.mask_dec:
        lines.append(f"Mask (decimal):     {summary.mask_dec}")
    if summary.mask_bin:
        lines.append(f"Mask (binary):      {summary.mask_bin}")
    if summary.network:
        lines.append(f"Network address:    {summary.network}")
    if summary.broadcast:
        lines.append(f"Broadcast address:  {summary.broadcast}")
    if summary.host_range:
        lines.append(f"Host range:         {summary.host_range}")
    if summary.usable_hosts is not None:
        lines.append(f"Usable hosts:       {summary.usable_hosts}")

    # Landmarks table
    lm = summary.landmarks or {}
    if lm:
        lines += ["", "Quick Landmarks", "----------------"]
        header = ["Prefix", "Mask", "“block size” position", "Block size", "Example networks", "Usable hosts"]

        examples = "(provide --ip)"
        if isinstance(lm.get("examples"), dict):
            cur = lm["examples"].get("current")
            nxt = lm["examples"].get("next")
            if cur and nxt:
                examples = f"{cur}, next: {nxt}"
            elif cur:
                examples = cur

        row = [
            lm.get("prefix", ""),
            lm.get("mask", ""),
            lm.get("block_position", ""),
            str(lm.get("block_size", "")),
            examples,
            str(lm.get("usable_hosts", "")),
        ]
        lines.append(_columns([header, row]))

        extras = [
            ["Wildcard mask",  lm.get("wildcard_mask", "")],
            ["Host bits",      str(lm.get("host_bits", ""))],
            ["Total addresses",str(lm.get("total_addresses", ""))],
        ]
        lines.append(_columns(extras))

    return "\n".join(lines)


# ---------------------------------------------------------------------------
# IPv6
# ---------------------------------------------------------------------------

def render_ipv6(summary: IPv6Summary) -> str:
    """
    Human-readable IPv6 summary including a "Quick Landmarks" table
    when landmark data is present.
    """
    lines: List[str] = []

    # Top summary block
    if summary.full:
        lines.append(f"IPv6 (full):        {summary.full}")
    if summary.compressed:
        lines.append(f"IPv6 (compressed):  {summary.compressed}")
    if summary.ip_bin:
        lines.append(f"IPv6 (binary):      {summary.ip_bin}")
    if summary.prefix is not None:
        lines.append(f"Mask (/prefix):     /{summary.prefix}")
    if summary.mask_hex:
        lines.append(f"Mask (hex full):    {summary.mask_hex}")
    if summary.mask_bin:
        lines.append(f"Mask (binary):      {summary.mask_bin}")
    if summary.network:
        lines.append(f"Network address:    {summary.network}")

    # Landmarks table
    lm = summary.landmarks or {}
    if lm:
        lines += ["", "Quick Landmarks", "----------------"]
        header = ["Prefix", "Host bits", "Total addresses", "Network"]
        row = [
            lm.get("prefix", ""),
            str(lm.get("host_bits", "")),
            str(lm.get("total_addresses", "")),
            lm.get("network", "(provide --ip)"),
        ]
        lines.append(_columns([header, row]))

        # Optional: /64s inside if present
        if "num_64s_inside" in lm:
            lines.append(_columns([["/64s inside", str(lm["num_64s_inside"])]]))

    return "\n".join(lines)


__all__ = ["render_ipv4", "render_ipv6"]

