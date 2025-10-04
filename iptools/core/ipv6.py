# iptools/core/ipv6.py

"""
iptools.core.ipv6
=================

Pure IPv6 conversion logic and summarization.

What you get
------------
- ipv6_to_binary(ip)            -> 128-bit binary grouped per 16 bits with ':'
- ipv6_from_binary(bits)        -> (full, compressed) textual IPv6 forms
- ipv6_mask_from_prefix(prefix) -> (mask_hex_full, mask_bin_grouped)
- summarize(...)                -> IPv6Summary dataclass with fields + "landmarks" data

Notes
-----
- All functions are *pure* (no I/O) and raise ValueError on invalid inputs.
- Binary inputs may include separators (spaces, dots, colons, underscores);
  we strip anything that isn't 0/1 before parsing.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional, Tuple, Dict, Any
import ipaddress

from .utils import clean_bin, group_bits


# ---------------------------------------------------------------------------
# Datamodel
# ---------------------------------------------------------------------------

@dataclass
class IPv6Summary:
    """
    Container for IPv6 summary details.

    Attributes:
        full:        Fully expanded IPv6 text (8 hextets).
        compressed:  Compressed canonical text.
        ip_bin:      128-bit binary grouped per 16 bits with ':'.
        prefix:      CIDR prefix length (0..128), if provided.
        mask_hex:    Subnet mask as 8 hextets (zero-padded, lowercase).
        mask_bin:    Subnet mask as 128-bit binary grouped per 16 bits with ':'.
        network:     Network address (when ip + prefix provided).
        landmarks:   Structured dict with "Quick Landmarks" data
                     (renderer formats this; see render layer).
    """
    full: Optional[str] = None
    compressed: Optional[str] = None
    ip_bin: Optional[str] = None
    prefix: Optional[int] = None
    mask_hex: Optional[str] = None
    mask_bin: Optional[str] = None
    network: Optional[str] = None
    landmarks: Optional[Dict[str, Any]] = None


# ---------------------------------------------------------------------------
# Conversions
# ---------------------------------------------------------------------------

def ipv6_to_binary(ipv6: str) -> str:
    """
    IPv6 textual (full or compressed) -> 128-bit binary grouped by 16 bits.

    Example:
        >>> ipv6_to_binary("2001:db8::1")
        '0010000000000001:0000110110111000:0000000000000000:...:0000000000000001'
    """
    addr = ipaddress.IPv6Address(ipv6)
    bits = format(int(addr), "0128b")
    return group_bits(bits, 16, ":")


def ipv6_from_binary(bin128: str) -> Tuple[str, str]:
    """
    128-bit binary (grouping optional) -> (full, compressed) IPv6 textual forms.

    Example:
        >>> ipv6_from_binary("0010000000000001" + "0"*112)
        ('2001:0000:0000:0000:0000:0000:0000:0000', '2001::')
    """
    bits = clean_bin(bin128)
    if len(bits) != 128:
        raise ValueError("IPv6 binary must be exactly 128 bits")
    addr = ipaddress.IPv6Address(int(bits, 2))
    return addr.exploded, str(addr)


def ipv6_mask_from_prefix(prefix: int) -> Tuple[str, str]:
    """
    Prefix (0..128) -> (mask_hex_full, mask_bin_grouped_by_16bits).

    Example:
        >>> ipv6_mask_from_prefix(64)
        ('ffff:ffff:ffff:ffff:0000:0000:0000:0000',
         '1111111111111111:...:0000000000000000')
    """
    if not (0 <= prefix <= 128):
        raise ValueError("IPv6 prefix must be in range 0..128")
    bits = "1" * prefix + "0" * (128 - prefix)
    grouped_bin = group_bits(bits, 16, ":")
    hex_full = ":".join(format(int(bits[i:i + 16], 2), "04x") for i in range(0, 128, 16))
    return hex_full, grouped_bin


# ---------------------------------------------------------------------------
# Summary (used by the CLI/render layer)
# ---------------------------------------------------------------------------

def summarize(
    ip: Optional[str],
    ip_bin: Optional[str],
    prefix: Optional[int],
) -> IPv6Summary:
    """
    Build a rich IPv6 summary from any combination of ip/ip_bin and prefix.

    Returns:
        IPv6Summary with computed binary/hex mask and network address (when possible)
        plus a `landmarks` dict for the "Quick Landmarks" table.

    Raises:
        ValueError when inputs are malformed (e.g., binary not 128 bits).
    """
    full = comp = None

    # Normalize address input
    if ip_bin and not ip:
        full, comp = ipv6_from_binary(ip_bin)
    if ip and not (full or comp):
        a = ipaddress.IPv6Address(ip)
        full, comp = a.exploded, str(a)
    if ip_bin is None and (full or comp):
        ip_bin = ipv6_to_binary(full or comp)

    # Compute mask + network if we have a prefix
    mask_hex = mask_bin = net_addr = None
    if prefix is not None:
        mask_hex, mask_bin = ipv6_mask_from_prefix(prefix)
        if full or comp:
            net = ipaddress.IPv6Network(f"{comp or full}/{prefix}", strict=False)
            net_addr = str(net.network_address)

    summary = IPv6Summary(
        full=full,
        compressed=comp,
        ip_bin=ip_bin,
        prefix=prefix,
        mask_hex=mask_hex,
        mask_bin=mask_bin,
        network=net_addr,
    )

    # Landmarks payload (renderer formats it)
    if prefix is not None:
        host_bits = 128 - prefix
        total = 2 ** host_bits
        landmarks: Dict[str, Any] = {
            "prefix": f"/{prefix}",
            "host_bits": host_bits,
            "total_addresses": total,
            "network": net_addr,
        }
        # /64 is the common subnet size; show how many /64s fit inside this prefix
        if prefix <= 64:
            landmarks["num_64s_inside"] = 2 ** (64 - prefix)
        summary.landmarks = landmarks

    return summary


__all__ = [
    "IPv6Summary",
    "ipv6_to_binary",
    "ipv6_from_binary",
    "ipv6_mask_from_prefix",
    "summarize",
]
