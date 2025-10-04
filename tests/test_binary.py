# tests/test_binary.py

import pytest

from iptools.core.binary import (
    octet_dec_to_bin,
    octet_bin_to_dec,
    any_dec_to_bin,
    any_bin_to_dec,
    hextet_hex_to_bin,
    hextet_bin_to_hex,
)


# -----------------------------
# Octet helpers
# -----------------------------

@pytest.mark.parametrize(
    "dec, bits",
    [
        (0,   "00000000"),
        (1,   "00000001"),
        (127, "01111111"),
        (128, "10000000"),
        (192, "11000000"),
        (255, "11111111"),
    ],
)
def test_octet_dec_to_bin(dec, bits):
    assert octet_dec_to_bin(dec) == bits


@pytest.mark.parametrize(
    "bits, dec",
    [
        ("00000000", 0),
        ("00000001", 1),
        ("01111111", 127),
        ("10000000", 128),
        ("11000000", 192),
        ("11111111", 255),
        ("1100 0000", 192),                 # spaces allowed
        ("11000000.00000000"[:8], 192),     # dots ignored but length considered after clean
    ],
)
def test_octet_bin_to_dec(bits, dec):
    assert octet_bin_to_dec(bits) == dec


@pytest.mark.parametrize("bad", [-1, 256, 999999])
def test_octet_dec_to_bin_invalid_range(bad):
    with pytest.raises(ValueError):
        octet_dec_to_bin(bad)


@pytest.mark.parametrize("bad", ["", "1", "111", "101010101", "abcdefgh"])
def test_octet_bin_to_dec_invalid_length(bad):
    with pytest.raises(ValueError):
        octet_bin_to_dec(bad)


# -----------------------------
# General decimal ↔ binary
# -----------------------------

@pytest.mark.parametrize(
    "n, expected",
    [
        (0, "0"),
        (1, "1"),
        (2, "10"),
        (5, "101"),
        (37, "100101"),
        (255, "11111111"),
        (256, "100000000"),
    ],
)
def test_any_dec_to_bin(n, expected):
    assert any_dec_to_bin(n) == expected


@pytest.mark.parametrize(
    "n, width, expected",
    [
        (0,   1,  "0"),
        (0,   8,  "00000000"),
        (5,   8,  "00000101"),
        (37,  8,  "00100101"),
        (255, 8,  "11111111"),
        (255, 16, "0000000011111111"),
    ],
)
def test_any_dec_to_bin_with_width(n, width, expected):
    assert any_dec_to_bin(n, width) == expected


@pytest.mark.parametrize("bad", [-1, -999])
def test_any_dec_to_bin_negative(bad):
    with pytest.raises(ValueError):
        any_dec_to_bin(bad)


@pytest.mark.parametrize(
    "bits, expected",
    [
        ("0", 0),
        ("1", 1),
        ("10", 2),
        ("101", 5),
        ("100101", 37),
        ("11111111", 255),
        ("0010 0101", 37),             # spaces allowed
        ("0001.0010:0011", 0b100100011),  # separators ignored
    ],
)
def test_any_bin_to_dec(bits, expected):
    assert any_bin_to_dec(bits) == expected


@pytest.mark.parametrize("bad", ["", "  . :  ", "foo"])
def test_any_bin_to_dec_invalid(bad):
    with pytest.raises(ValueError):
        any_bin_to_dec(bad)


# -----------------------------
# Hextet helpers (IPv6 16-bit)
# -----------------------------

@pytest.mark.parametrize(
    "hex_in, bits_out",
    [
        ("0",     "0000000000000000"),
        ("f",     "0000000000001111"),
        ("00f0",  "0000000011110000"),
        ("f0f0",  "1111000011110000"),
        ("0x002a","0000000000101010"),
        ("FFFF",  "1111111111111111"),
    ],
)
def test_hextet_hex_to_bin(hex_in, bits_out):
    assert hextet_hex_to_bin(hex_in) == bits_out


@pytest.mark.parametrize(
    "bits_in, hex_out",
    [
        ("0000000000000000", "0000"),
        ("0000000000001111", "000f"),
        ("1111000011110000", "f0f0"),
        ("0000000000101010", "002a"),
        ("1111111111111111", "ffff"),
    ],
)
def test_hextet_bin_to_hex(bits_in, hex_out):
    assert hextet_bin_to_hex(bits_in) == hex_out


@pytest.mark.parametrize("bad", ["", "g", "zzzz", "12345", "0x12345"])
def test_hextet_hex_to_bin_invalid(bad):
    with pytest.raises(ValueError):
        hextet_hex_to_bin(bad)


@pytest.mark.parametrize("bad", ["1", "111", "1"*15, "1"*17, "abc"])
def test_hextet_bin_to_hex_invalid(bad):
    with pytest.raises(ValueError):
        hextet_bin_to_hex(bad)
