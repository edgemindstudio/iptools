# tests/test_ipv6.py

import pytest

from iptools.core.ipv6 import (
    ipv6_to_binary,
    ipv6_from_binary,
    ipv6_mask_from_prefix,
    summarize,
)


# -----------------------------
# Conversions
# -----------------------------

def test_ipv6_to_binary_known_value():
    # 2001:db8::1
    expected = (
        "0010000000000001:"
        "0000110110111000:"
        "0000000000000000:"
        "0000000000000000:"
        "0000000000000000:"
        "0000000000000000:"
        "0000000000000000:"
        "0000000000000001"
    )
    assert ipv6_to_binary("2001:db8::1") == expected


def test_ipv6_from_binary_roundtrip_and_separators():
    bits = (
        "0010000000000001:"
        "0000110110111000 "
        "0000000000000000:"
        "0000000000000000:"
        "0000000000000000:"
        "0000000000000000:"
        "0000000000000000:"
        "0000000000000001"
    )
    full, comp = ipv6_from_binary(bits)
    assert full == "2001:0db8:0000:0000:0000:0000:0000:0001"
    assert comp == "2001:db8::1"

    # Round trip using the helper
    back_full, back_comp = ipv6_from_binary(ipv6_to_binary("2001:db8::1"))
    assert back_comp == "2001:db8::1"
    assert back_full == "2001:0db8:0000:0000:0000:0000:0000:0001"


@pytest.mark.parametrize(
    "bad",
    ["", "0"*127, "0"*129, "zzz", "10102" * 30],
)
def test_ipv6_from_binary_invalid_length_or_chars(bad):
    with pytest.raises(ValueError):
        ipv6_from_binary(bad)


# -----------------------------
# Mask from prefix
# -----------------------------

@pytest.mark.parametrize(
    "prefix, hex_mask, startswith_bin, endswith_bin",
    [
        (0,  "0000:0000:0000:0000:0000:0000:0000:0000", "", "0000000000000000"),
        (64, "ffff:ffff:ffff:ffff:0000:0000:0000:0000",
             "1111111111111111:1111111111111111:1111111111111111:1111111111111111",  # first 4 hextets
             "0000000000000000"),
        (128,"ffff:ffff:ffff:ffff:ffff:ffff:ffff:ffff",
             "1111111111111111", "1111111111111111"),
    ],
)
def test_ipv6_mask_from_prefix(prefix, hex_mask, startswith_bin, endswith_bin):
    h, b = ipv6_mask_from_prefix(prefix)
    assert h == hex_mask
    # spot-check binary grouping
    if startswith_bin:
        assert b.split(":")[0:len(startswith_bin.split(":"))] == startswith_bin.split(":")
    assert b.split(":")[-1] == endswith_bin


@pytest.mark.parametrize("bad", [-1, 129])
def test_ipv6_mask_from_prefix_invalid(bad):
    with pytest.raises(ValueError):
        ipv6_mask_from_prefix(bad)


# -----------------------------
# summarize() behavior
# -----------------------------

def test_summarize_ipv6_64_basic():
    out = summarize(ip="2001:db8::1", ip_bin=None, prefix=64)
    # Address forms
    assert out.compressed == "2001:db8::1"
    assert out.full == "2001:0db8:0000:0000:0000:0000:0000:0001"
    # Binary and mask
    assert out.ip_bin.startswith("0010000000000001:0000110110111000:")
    assert out.mask_hex == "ffff:ffff:ffff:ffff:0000:0000:0000:0000"
    assert out.mask_bin.split(":")[0] == "1111111111111111"
    # Network address
    assert out.network == "2001:db8::"
    # Landmarks
    lm = out.landmarks
    assert lm is not None
    assert lm["prefix"] == "/64"
    assert lm["host_bits"] == 64
    assert lm["total_addresses"] == 2 ** 64
    # /64s inside a /64 is 1
    assert lm.get("num_64s_inside") == 1


def test_summarize_from_binary_only_with_prefix_128():
    # ::1 at /128
    bits = (
        "0000000000000000:"
        "0000000000000000:"
        "0000000000000000:"
        "0000000000000000:"
        "0000000000000000:"
        "0000000000000000:"
        "0000000000000000:"
        "0000000000000001"
    )
    out = summarize(ip=None, ip_bin=bits, prefix=128)
    assert out.compressed == "::1"
    assert out.full == "0000:0000:0000:0000:0000:0000:0000:0001"
    assert out.mask_hex == "ffff:ffff:ffff:ffff:ffff:ffff:ffff:ffff"
    assert out.network == "::1"
    lm = out.landmarks
    assert lm is not None
    assert lm["host_bits"] == 0
    assert lm["total_addresses"] == 1
    assert "num_64s_inside" not in lm  # only present when prefix <= 64
