"""Tier 0 rebuild of the bullet-hell-engine packages (music engine, task 3).

The book's engines/music/__init__.py pins BLAS to one thread before numpy is
imported so that two runs on the same machine give the same bytes. This
rebuild keeps that habit. Nothing here imports numpy or opens a socket.
"""

import os

for _name in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "MKL_NUM_THREADS",
    "NUMEXPR_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
):
    os.environ.setdefault(_name, "1")

__all__ = ["music"]
