# iptools

Lightweight utilities for **IPv4/IPv6 conversion** and **subnet math**, plus handy
**decimal ⇄ binary** helpers. Ships with a clean CLI and a reusable core library.

> Python **3.8+**, no runtime deps (stdlib only).

---

## Features

- **IPv4**
  - IP ⇄ 32-bit binary (accepts dotted/undotted with separators)
  - Mask ⇄ CIDR prefix
  - Network / broadcast / usable host range (RFC 3021 for /31 handled)
  - **Quick Landmarks** table:
    - Prefix, mask, *“block size” position*, block size, example networks, usable hosts
    - Extras: wildcard mask, host bits, total addresses
- **IPv6**
  - IPv6 ⇄ 128-bit binary (grouped per 16 bits)
  - Mask from prefix (full 8-hextet hex + grouped binary)
  - Network address (when prefix provided)
  - **Quick Landmarks** table: prefix, host bits, total addresses, and “/64s inside”
- **Binary helpers**
  - **Octet**: decimal octet ⇄ 8-bit binary octet
  - **General**: decimal ⇄ binary (any size, optional zero-padding)
  - (Library also exposes IPv6 hextet helpers)

---

## Install

From a local checkout:

```bash
  pip install -e .
```
This installs the iptools console command and the iptools Python package.

# CLI Usage
```css
iptools --version
iptools <command> [options]
```

## Commands
- **ipv4** — IPv4 conversions & summary (with landmarks)

- **ipv6** — IPv6 conversions & summary (with landmarks)

- **octet** — Decimal octet ⇄ 8-bit binary octet

- **bin** — General decimal ⇄ binary converter (any size, optional zero-padding)

## Examples
```bash
    # IPv4 with /prefix
    iptools ipv4 --ip 192.168.4.6 --prefix 22
    
    # IPv4 with dotted mask (prefix derived automatically)
    iptools ipv4 --ip 10.0.0.1 --mask 255.255.255.0
    
    # IPv4 from dotted/undotted binary
    iptools ipv4 --ip-bin 11000000.10101000.00000100.00000110
    
    # IPv6 with /prefix
    iptools ipv6 --ip 2001:db8::1 --prefix 64
    
    # Octet helpers
    iptools octet --dec 192          # -> 11000000
    iptools octet --bin 11000000     # -> 192
    
    # General decimal/binary
    iptools bin --dec 37             # -> 100101
    iptools bin --dec 37 --width 8   # -> 00100101
    iptools bin --bin 100101         # -> 37
```
## Quick Landmarks (IPv4)
For each IPv4 query with a prefix/mask, the tool prints a short “landmarks” table to help build intuition:
```
    +---------+----------------+----------------+----------------+----------------+----------------+----------------+----------------+
    | Prefix  | Mask           | Block Size Pos | Block Size     | Example Nets   | Usable Hosts   | Wildcard Mask  | Host Bits      |
    +---------+----------------+----------------+----------------+----------------+----------------+----------------+----------------+
    | /22     | 
                
```
## Extras printed below the table:
- Wildcard mask (inverse of the subnet mask)

- Host bits and Total addresses

Example for /24:

- Mask: 255.255.255.0

- “block size” position: 4th octet

- Block size: 256

- Example networks: 192.168.6.0–192.168.6.255 (and next: 192.168.7.0/24 if IP given)

- Usable hosts: 254

- Extras: wildcard 0.0.0.255, host bits 8, total addresses 256

# Library API
You can import the pure logic directly in Python:
```python
    from iptools import (
        summarize_ipv4, IPv4Summary,
        summarize_ipv6, IPv6Summary,
        any_dec_to_bin, any_bin_to_dec,
        octet_dec_to_bin, octet_bin_to_dec,
    )
    
    s = summarize_ipv4(ip="192.168.6.42", ip_bin=None, mask=None, prefix=24)
    print(s.network)         # "192.168.6.0"
    print(s.usable_hosts)    # 254
    
    print(any_dec_to_bin(37, width=8))   # "00100101"
    print(octet_dec_to_bin(192))         # "11000000"
```
All “core” functions are pure (no printing/I/O). Rendering to strings happens in iptools.render.

# Project Layout
```php
    iptools/
    ├─ pyproject.toml
    ├─ README.md
    ├─ iptools/
    │  ├─ __init__.py           # version + public API re-exports
    │  ├─ __main__.py           # `python -m iptools`
    │  ├─ cli.py                # CLI wiring (argparse; prints results)
    │  ├─ render.py             # formatting tables/strings (no business logic)
    │  └─ core/                 # pure logic (no printing)
    │     ├─ __init__.py
    │     ├─ utils.py           # shared helpers (clean_bin, group_bits, tables)
    │     ├─ binary.py          # octet & general decimal/binary (+ IPv6 hextet)
    │     ├─ ipv4.py            # IPv4 conversions + summary dataclass
    │     └─ ipv6.py            # IPv6 conversions + summary dataclass
    └─ tests/
       ├─ test_binary.py
       ├─ test_ipv4.py
       └─ test_ipv6.py
```
# Testing
```bash
    # optional: install dev extras
    pip install -e .[dev]
    
    # run tests
    pytest -q
```
---
## Error Messages & Exit Codes
- The CLI prints concise error messages (e.g., “IPv4 binary must be exactly 32 bits”). 
- Exit codes: 0 success, 2 argparse usage error, 1 other errors.

---

## Notes & Design Choices
- Uses stdlib ipaddress for correctness and edge cases. 
- Binary inputs can include separators (., :, spaces, _); non-0/1 are stripped. 
- IPv4 mask binary is validated for contiguity (all 1s then all 0s). 
- /31 is treated per RFC 3021 (2 usable, no traditional broadcast). 
- Render and core are separated for clean reuse (e.g., web/GUI later).
---

## Changelog
- 0.1.0 
- - Initial public structure: CLI + core layers 
- - IPv4/IPv6 conversions and summaries 
- - Quick Landmarks tables (IPv4 & IPv6)
- - Binary helpers (octet + general), hextet helpers in library

# License
MIT © EdgeMind Studio