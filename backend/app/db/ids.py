"""UUIDv7 generator (RFC 9562): time-ordered IDs keep B-tree inserts local.

Python 3.12 and PostgreSQL 16 have no built-in v7, so generate it here.
"""

import os
import time
import uuid

_RAND_B_MASK = (1 << 62) - 1


def uuid7() -> uuid.UUID:
    ts_ms = time.time_ns() // 1_000_000
    rand = int.from_bytes(os.urandom(10), "big")  # 80 random bits; 74 used
    value = (ts_ms & ((1 << 48) - 1)) << 80  # unix_ts_ms (48 bits)
    value |= 0x7 << 76  # version 7
    value |= ((rand >> 62) & 0xFFF) << 64  # rand_a (12 bits)
    value |= 0b10 << 62  # RFC 4122 variant
    value |= rand & _RAND_B_MASK  # rand_b (62 bits)
    return uuid.UUID(int=value)
