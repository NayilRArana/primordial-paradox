#!/usr/bin/env python3
"""share.py: placeholder for the sharing and backup packer.

The real share.py packs the project and its git history into one Python file
and unpacks it again. This rebuild only needs the stub: it reports that
packing is not implemented and exits 0, so the gate can find the tool.
"""

from __future__ import annotations

import sys


def main(argv=None):
    print("share.py stub: packing and unpacking are not implemented here.")
    print("Tests: 0 passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
