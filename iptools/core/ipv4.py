# iptools/core/ipv4.py

"""
iptools.core.ipv4
=================

Pure IPv4 conversion logic and summarization.

What you get
------------
- ipv4_to_binary(ip)           -> dotted 32-bit binary string
- ipv4_from_binary(bits)       -> dotted decimal IPv4 string
- ipv4_mask_to_prefix(mask)    -> CIDR prefix from dotted-decimal mask or binary
- ipv4_prefix_to_mask(prefix)  -> (dotted-decimal mask, dotted-binary mask)
- summarize(...)               -> IPv4Summary dataclass with fields + "landmarks" data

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
import re

from .utils import clean_bin, group_bits


# ---------------------------------------------------------------------------
# Datamodel
# ---------------------------------------------------------------------------

@dataclass
class IPv4Summary:
    """
    Container for IPv4 summary details.

    Attributes:
        ip_dec:       IPv4 address (dotted decimal).
        ip_bin:       IPv4 address (dotted binary, 8-bit groups).
        mask_dec:     Subnet mask in dotted decimal.
        mask_bin:     Subnet mask in dotted binary.
        prefix:       CIDR prefix length (0..32).
        network:      Network address for (ip/prefix) if both provided.
        broadcast:    Broadcast address for (ip/prefix) if applicable.
        host_range:   First–last usable host range string.
        usable_hosts: Number of usable hosts (special-cased for /31, /32).
        landmarks:    Structured dict with "Quick Landmarks" data
                      (renderer formats this; see render layer).
    """
    ip_dec: Optional[str] = None
    ip_bin: Optional[str] = None
    mask_dec: Optional[str] = None
    mask_bin: Optional[str] = None
    prefix: Optional[int] = None
    network: Optional[str] = None
    broadcast: Optional[str] = None
    host_range: Optional[str] = None
    usable_hosts: Optional[int] = None
    landmarks: Optional[Dict[str, Any]] = None  # renderer-friendly payload


# ---------------------------------------------------------------------------
# Conversions
# ---------------------------------------------------------------------------

def ipv4_to_binary(ip: str) -> str:
    """
    IPv4 dotted-decimal -> dotted 32-bit binary (8-bit groups).

    Example:
        >>> ipv4_to_binary("192.168.1.1")
        '11000000.10101000.00000001.00000001'
    """
    addr = ipaddress.IPv4Address(ip)
    bits = format(int(addr), "032b")
    return group_bits(bits, 8, ".")


def ipv4_from_binary(bin_ip: str) -> str:
    """
    32-bit binary (dotted/undotted/with separators) -> IPv4 dotted-decimal.

    Example:
        >>> ipv4_from_binary("11000000.10101000 00000001:00000001")
        '192.168.1.1'
    """
    bits = clean_bin(bin_ip)
    if len(bits) != 32:
        raise ValueError("IPv4 binary must be exactly 32 bits")
    return str(ipaddress.IPv4Address(int(bits, 2)))


def _mask_bits_to_prefix(bits: str) -> int:
    """
    Internal: validate 32-bit binary mask contiguity and return prefix length.

    A valid mask is 1* 0* (all ones then all zeros); any '1' after the first '0'
    is invalid.
    """
    if len(bits) != 32:
        raise ValueError("IPv4 mask binary must be exactly 32 bits")
    first_zero = bits.find("0")
    if first_zero == -1:
        return 32
    if "1" in bits[first_zero:]:
        raise ValueError("IPv4 mask must be contiguous (all 1s then all 0s)")
    return first_zero


def ipv4_mask_to_prefix(mask: str) -> int:
    """
    Accept dotted-decimal mask (e.g., 255.255.255.0) OR 32-bit binary (with/without separators)
    and return the CIDR prefix length.

    Uses stdlib `ipaddress` for dotted Decimal; strict contiguity check for binary.
    """
    if re.fullmatch(r"(?:\d{1,3}\.){3}\d{1,3}", mask):
        net = ipaddress.IPv4Network(f"0.0.0.0/{mask}", strict=False)
        return net.prefixlen
    bits = clean_bin(mask)
    return _mask_bits_to_prefix(bits)


def ipv4_prefix_to_mask(prefix: int) -> Tuple[str, str]:
    """
    Prefix (0..32) -> (mask dotted-decimal, mask dotted-binary).

    Example:
        >>> ipv4_prefix_to_mask(24)
        ('255.255.255.0', '11111111.11111111.11111111.00000000')
    """
    if not (0 <= prefix <= 32):
        raise ValueError("IPv4 prefix must be in range 0..32")
    bits = "1" * prefix + "0" * (32 - prefix)
    dotted_bin = group_bits(bits, 8, ".")
    dotted_dec = ".".join(str(int(bits[i:i + 8], 2)) for i in range(0, 32, 8))
    return dotted_dec, dotted_bin


def _wildcard_from_mask(mask_dec: str) -> str:
    """Inverse mask (255 - octet) per octet."""
    parts = [int(p) for p in mask_dec.split(".")]
    return ".".join(str(255 - p) for p in parts)


# ---------------------------------------------------------------------------
# Summary (used by the CLI/render layer)
# ---------------------------------------------------------------------------

def summarize(
    ip: Optional[str],
    ip_bin: Optional[str],
    mask: Optional[str],
    prefix: Optional[int],
) -> IPv4Summary:
    """
    Build a rich IPv4 summary from any combination of ip/ip_bin and mask/prefix.

    Returns:
        IPv4Summary with computed binary/decimal fields, network/broadcast/hosts,
        and a `landmarks` dict containing data for the "Quick Landmarks" table.

    Raises:
        ValueError when inputs are malformed (e.g., bad binary sizes).
    """
    # Normalize IP: prefer decimal, derive missing binary/decimal as needed.
    if ip_bin and not ip:
        ip = ipv4_from_binary(ip_bin)
    if ip and not ip_bin:
        ip_bin = ipv4_to_binary(ip)

    # Normalize mask/prefix: compute the missing piece.
    mask_bin = None
    if mask is not None and prefix is None:
        prefix = ipv4_mask_to_prefix(mask)
    if prefix is not None and mask is None:
        mask, mask_bin = ipv4_prefix_to_mask(prefix)
    elif mask is not None:
        # Compute binary mask via derived prefix for display
        try:
            p2 = ipv4_mask_to_prefix(mask)
            _, mask_bin = ipv4_prefix_to_mask(p2)
        except Exception:
            pass  # leave None if invalid; error will surface if used downstream

    summary = IPv4Summary(
        ip_dec=ip, ip_bin=ip_bin, mask_dec=mask, mask_bin=mask_bin, prefix=prefix
    )

    # Network/broadcast/host range + usable capacity (RFC 3021 for /31)
    net = None
    if ip and prefix is not None:
        net = ipaddress.IPv4Network(f"{ip}/{prefix}", strict=False)
        summary.network = str(net.network_address)
        summary.broadcast = str(net.broadcast_address)
        if prefix == 32:
            summary.host_range = f"{net.network_address} – {net.network_address}"
            summary.usable_hosts = 1
        elif prefix == 31:
            hosts = list(net.hosts())
            summary.host_range = f"{hosts[0]} – {hosts[1]}"
            summary.usable_hosts = 2
        else:
            first = net.network_address + 1
            last = net.broadcast_address - 1
            summary.host_range = f"{first} – {last}"
            summary.usable_hosts = max(int(net.num_addresses) - 2, 0)

    # Landmarks payload (renderer turns this into a nice table)
    if prefix is not None:
        full_octets, rem = divmod(prefix, 8)
        pos = min(full_octets + 1, 4)
        ord_map = {1: "1st", 2: "2nd", 3: "3rd", 4: "4th"}
        block_position = f"{ord_map.get(pos, f'{pos}th')} octet"
        block_size = 256 if rem == 0 else 2 ** (8 - rem)

        mask_dec, _ = ipv4_prefix_to_mask(prefix)
        wildcard = _wildcard_from_mask(mask_dec)
        host_bits = 32 - prefix
        total = 2 ** host_bits
        usable = 1 if prefix == 32 else (2 if prefix == 31 else max(total - 2, 0))

        examples: Optional[Dict[str, str]] = None
        if net:
            next_net = ipaddress.IPv4Address(int(net.network_address) + total)
            examples = {
                "current": f"{net.network_address}–{net.broadcast_address}",
                "next": f"{next_net}/{prefix}",
            }

        summary.landmarks = {
            "prefix": f"/{prefix}",
            "mask": mask_dec,
            "block_position": block_position,
            "block_size": block_size,
            "examples": examples,                 # dict or None
            "usable_hosts": usable,
            "wildcard_mask": wildcard,
            "host_bits": host_bits,
            "total_addresses": total,
        }

    return summary


__all__ = [
    "IPv4Summary",
    "ipv4_to_binary",
    "ipv4_from_binary",
    "ipv4_mask_to_prefix",
    "ipv4_prefix_to_mask",
    "summarize",
]
