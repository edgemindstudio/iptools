# tests/test_ipv4.py

import pytest

from iptools.core.ipv4 import (
    ipv4_to_binary,
    ipv4_from_binary,
    ipv4_mask_to_prefix,
    ipv4_prefix_to_mask,
    summarize,
)


# -----------------------------
# Basic conversions
# -----------------------------

def test_ipv4_to_binary():
    assert ipv4_to_binary("192.168.1.1") == "11000000.10101000.00000001.00000001"


def test_ipv4_from_binary_roundtrip_and_separators():
    bits = "11000000.10101000 00000001:00000001"
    assert ipv4_from_binary(bits) == "192.168.1.1"
    # round trip
    ip = "10.0.0.5"
    assert ipv4_from_binary(ipv4_to_binary(ip)) == ip


@pytest.mark.parametrize(
    "bad_bits",
    [
        "", "1", "0"*31, "0"*33, "abc", "10102010"*4,
    ],
)
def test_ipv4_from_binary_invalid_lengths(bad_bits):
    with pytest.raises(ValueError):
        ipv4_from_binary(bad_bits)


# -----------------------------
# Mask ⇄ prefix
# -----------------------------

@pytest.mark.parametrize(
    "mask, prefix",
    [
        ("255.255.255.255", 32),
        ("255.255.255.254", 31),
        ("255.255.255.0", 24),
        ("255.255.252.0", 22),
        ("0.0.0.0", 0),
    ],
)
def test_mask_to_prefix_dotted(mask, prefix):
    assert ipv4_mask_to_prefix(mask) == prefix


@pytest.mark.parametrize(
    "mask_bits, prefix",
    [
        ("1"*32, 32),
        ("1"*31 + "0", 31),
        ("1"*24 + "0"*8, 24),
        ("1"*22 + "0"*10, 22),
        ("0"*32, 0),
        ("11111111.11111111 11111111:00000000", 24),  # separators allowed
    ],
)
def test_mask_to_prefix_binary(mask_bits, prefix):
    assert ipv4_mask_to_prefix(mask_bits) == prefix


@pytest.mark.parametrize(
    "invalid_bits",
    [
        "1"*16 + "0"*8 + "1" + "0"*7,  # non-contiguous (1 after 0)
        "1"*15,                        # wrong length
        "x"*32,                        # bad chars
    ],
)
def test_mask_to_prefix_binary_invalid(invalid_bits):
    with pytest.raises(ValueError):
        ipv4_mask_to_prefix(invalid_bits)


@pytest.mark.parametrize(
    "prefix, mask_dec, mask_bin",
    [
        (24, "255.255.255.0",  "11111111.11111111.11111111.00000000"),
        (22, "255.255.252.0",  "11111111.11111111.11111100.00000000"),
        (31, "255.255.255.254","11111111.11111111.11111111.11111110"),
        (32, "255.255.255.255","11111111.11111111.11111111.11111111"),
        (0,  "0.0.0.0",        "00000000.00000000.00000000.00000000"),
    ],
)
def test_prefix_to_mask(prefix, mask_dec, mask_bin):
    dec, b = ipv4_prefix_to_mask(prefix)
    assert dec == mask_dec
    assert b == mask_bin


@pytest.mark.parametrize("bad", [-1, 33])
def test_prefix_to_mask_invalid(bad):
    with pytest.raises(ValueError):
        ipv4_prefix_to_mask(bad)


# -----------------------------
# summarize() behavior
# -----------------------------

def test_summarize_ipv4_24_basic():
    # /24 block should have network/broadcast/host range and 254 usable
    out = summarize(ip="192.168.6.42", ip_bin=None, mask=None, prefix=24)
    assert out.ip_dec == "192.168.6.42"
    assert out.prefix == 24
    assert out.mask_dec == "255.255.255.0"
    assert out.network == "192.168.6.0"
    assert out.broadcast == "192.168.6.255"
    assert out.host_range == "192.168.6.1 – 192.168.6.254"
    assert out.usable_hosts == 254

    # Landmarks
    lm = out.landmarks
    assert lm is not None
    assert lm["prefix"] == "/24"
    assert lm["mask"] == "255.255.255.0"
    assert lm["block_position"] == "4th octet"
    assert lm["block_size"] == 256
    assert lm["wildcard_mask"] == "0.0.0.255"
    assert lm["host_bits"] == 8
    assert lm["total_addresses"] == 256
    # Example networks should include the current block
    assert isinstance(lm["examples"], dict)
    assert lm["examples"]["current"] == "192.168.6.0–192.168.6.255"


def test_summarize_ipv4_22_block_position_and_examples():
    out = summarize(ip="10.2.3.4", ip_bin=None, mask=None, prefix=22)
    lm = out.landmarks
    assert lm["block_position"] == "3rd octet"  # /22 flips in the 3rd octet
    assert lm["block_size"] == 4                # size in that octet
    # Example "current" network must align to /22 boundary
    assert lm["examples"]["current"].endswith("–10.2.7.255") or lm["examples"]["current"].endswith("–10.2.3.255")


def test_summarize_ipv4_31_and_32_special_cases():
    # /31: two usable (RFC 3021)
    out31 = summarize(ip="203.0.113.10", ip_bin=None, mask=None, prefix=31)
    assert out31.usable_hosts == 2
    # host range should be the two addresses
    assert " – " in out31.host_range

    # /32: one usable (host route)
    out32 = summarize(ip="203.0.113.10", ip_bin=None, mask=None, prefix=32)
    assert out32.usable_hosts == 1
    assert out32.host_range == "203.0.113.10 – 203.0.113.10"


def test_summarize_with_mask_only_and_binary_inputs():
    # Provide dotted mask, derive prefix and binary
    out = summarize(ip=None, ip_bin="11000000.10101000.00000110.00000010", mask="255.255.252.0", prefix=None)
    assert out.ip_dec == "192.168.6.2"
    assert out.prefix == 22
    assert out.mask_bin == "11111111.11111111.11111100.00000000"

    # Provide binary mask, ensure prefix derived and network computed when ip provided
    out2 = summarize(ip="172.16.8.10", ip_bin=None, mask="11111111.11111111.11111000.00000000", prefix=None)
    assert out2.prefix == 21
    assert out2.network == "172.16.8.0"


def test_summarize_without_ip_has_landmarks_but_no_examples():
    out = summarize(ip=None, ip_bin=None, mask=None, prefix=24)
    assert out.landmarks is not None
    assert out.landmarks["examples"] is None
