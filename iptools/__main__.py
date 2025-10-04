# iptools/__main__.py

"""
iptools.__main__
================

Module entry point so you can run the CLI with:

    python -m iptools

It simply delegates to the package CLI's `main()` function and exits with
its return code.
"""

from __future__ import annotations

import sys
from .cli import main as _cli_main


def _run() -> int:
    """Invoke the CLI and return its exit status."""
    return _cli_main()


if __name__ == "__main__":
    sys.exit(_run())
