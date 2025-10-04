# iptools/cli.py

"""
iptools.cli
===========

Thin CLI layer that maps argparse options to the core logic and renderers.

Design
------
- This module contains *only* interface code (parsing args, printing results).
- All business logic lives in iptools.core.*, and formatting in iptools.render.
- Return integer exit codes; never raise unhandled exceptions to the shell.

Commands
--------
- ipv4:  IPv4 conversions & summary (with landmarks)
- ipv6:  IPv6 conversions & summary (with landmarks)
- octet: Decimal octet ⇄ 8-bit binary octet
- bin:   General decimal ⇄ binary (any size, optional zero-padding)

Examples
--------
iptools ipv4 --ip 192.168.4.6 --prefix 22
iptools ipv4 --ip 10.0.0.1 --mask 255.255.255.0
iptools ipv6 --ip 2001:db8::1 --prefix 64
iptools octet --dec 192
iptools bin --dec 37 --width 8
"""

from __future__ import annotations

import argparse
import sys

from . import __version__  # exposed in iptools/__init__.py
from .core import binary, ipv4, ipv6
from .render import render_ipv4, render_ipv6


def _add_ipv4_subparser(sub: argparse._SubParsersAction) -> None:
    p4 = sub.add_parser(
        "ipv4",
        help="IPv4 conversions & summary (with landmarks)",
        description="IPv4 address conversions, mask/prefix math, and a Quick Landmarks table.",
    )
    p4.add_argument("--ip", help="IPv4 dotted decimal, e.g., 192.168.4.6")
    p4.add_argument("--ip-bin", help="IPv4 binary (32 bits; dots/colons/spaces allowed)")
    p4.add_argument("--mask", help="IPv4 mask (dotted decimal or 32-bit binary)")
    p4.add_argument("--prefix", type=int, help="IPv4 prefix length (0..32)")


def _add_ipv6_subparser(sub: argparse._SubParsersAction) -> None:
    p6 = sub.add_parser(
        "ipv6",
        help="IPv6 conversions & summary (with landmarks)",
        description="IPv6 address conversions, mask from prefix, and Quick Landmarks.",
    )
    p6.add_argument("--ip", help="IPv6 (compressed or full)")
    p6.add_argument("--ip-bin", help="IPv6 128-bit binary (grouping optional)")
    p6.add_argument("--prefix", type=int, help="IPv6 prefix length (0..128)")


def _add_octet_subparser(sub: argparse._SubParsersAction) -> None:
    po = sub.add_parser(
        "octet",
        help="Octet helper (0..255) ⇄ 8-bit binary",
        description="Convert decimal octet ↔ 8-bit binary octet.",
    )
    g = po.add_mutually_exclusive_group(required=True)
    g.add_argument("--dec", type=int, help="Decimal octet [0..255]")
    g.add_argument("--bin", help="8-bit binary, e.g., 11000000 (separators allowed)")


def _add_bin_subparser(sub: argparse._SubParsersAction) -> None:
    pb = sub.add_parser(
        "bin",
        help="General decimal ⇄ binary converter",
        description="Convert any non-negative integer to/from binary (optional zero-padding).",
    )
    gb = pb.add_mutually_exclusive_group(required=True)
    gb.add_argument("--dec", type=int, help="Non-negative integer (decimal)")
    gb.add_argument("--bin", help="Binary string (any length; separators allowed)")
    pb.add_argument("--width", type=int, help="Zero-pad output binary to N bits (with --dec)")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="iptools",
        description="IP converters & subnet tools (IPv4/IPv6 + decimal/binary helpers)",
        epilog=(
            "Examples:\n"
            "  iptools ipv4 --ip 192.168.4.6 --prefix 22\n"
            "  iptools ipv4 --ip 10.0.0.1 --mask 255.255.255.0\n"
            "  iptools ipv6 --ip 2001:db8::1 --prefix 64\n"
            "  iptools octet --dec 192\n"
            "  iptools bin --dec 37 --width 8\n"
        ),
        formatter_class=argparse.RawTextHelpFormatter,
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")

    sub = parser.add_subparsers(dest="cmd", required=True)
    _add_ipv4_subparser(sub)
    _add_ipv6_subparser(sub)
    _add_octet_subparser(sub)
    _add_bin_subparser(sub)

    return parser


def main(argv=None) -> int:
    """
    Entry point for the console script. Returns an integer exit status.

    Returns:
        0 on success, 2 on argparse usage errors, 1 on other errors.
    """
    parser = build_parser()
    try:
        args = parser.parse_args(argv)

        if args.cmd == "octet":
            if args.dec is not None:
                print(f"{args.dec} -> {binary.octet_dec_to_bin(args.dec)}")
            else:
                print(f"{args.bin} -> {binary.octet_bin_to_dec(args.bin)}")
            return 0

        if args.cmd == "bin":
            if args.dec is not None:
                print(binary.any_dec_to_bin(args.dec, args.width))
            else:
                print(binary.any_bin_to_dec(args.bin))
            return 0

        if args.cmd == "ipv4":
            summary = ipv4.summarize(args.ip, args.ip_bin, args.mask, args.prefix)
            print(render_ipv4(summary))
            return 0

        if args.cmd == "ipv6":
            summary = ipv6.summarize(args.ip, args.ip_bin, args.prefix)
            print(render_ipv6(summary))
            return 0

        # Should never reach here because subparser is required
        parser.error("Unknown command")
        return 2

    except SystemExit as e:
        # argparse uses SystemExit(2) for usage errors; propagate code.
        return e.code
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
