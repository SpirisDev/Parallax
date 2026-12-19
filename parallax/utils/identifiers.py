"""Identifier generation utilities."""

from __future__ import annotations

import uuid as _uuid
from typing import Optional
from parallax.utils.random import RandomContext


def generate_uuid(
    version: int = 4,
    ctx: Optional[RandomContext] = None,
) -> str:
    """Generate a UUID string.

    Args:
        version: UUID version (1 or 4).
        ctx: Optional RandomContext for version 4 (uses ctx randomness).

    Returns:
        A UUID string.
    """
    if version == 1:
        return str(_uuid.uuid1())
    if version == 4:
        if ctx is None:
            return str(_uuid.uuid4())
        # Derive UUID bytes from the context's RNG for determinism
        bytes_val = bytes(int(ctx.random() * 256) for _ in range(16))
        # Set version bits
        b = bytearray(bytes_val)
        b[6] = (b[6] & 0x0F) | 0x40
        b[8] = (b[8] & 0x3F) | 0x80
        return str(_uuid.UUID(bytes=bytes(b)))
    raise ValueError(f"Unsupported UUID version: {version}")


def generate_ulid(ctx: Optional[RandomContext] = None) -> str:
    """Generate a ULID-like identifier.

    Args:
        ctx: Optional RandomContext for the random portion.

    Returns:
        A 26-character ULID string.
    """
    import time

    timestamp = int(time.time() * 1000)
    ts_bytes = timestamp.to_bytes(6, "big")
    if ctx is not None:
        rand_bytes = bytes(int(ctx.random() * 256) for _ in range(10))
    else:
        import os

        rand_bytes = os.urandom(10)
    encoded = _encode_base32(ts_bytes + rand_bytes)
    # ULID is fixed 26 Crockford-base32 characters (128 bits)
    return encoded.rjust(26, "0")


def _encode_base32(data: bytes) -> str:
    """Encode bytes using Crockford's Base32."""
    alphabet = "0123456789ABCDEFGHJKMNPQRSTVWXYZ"
    # Convert to a big integer
    num = int.from_bytes(data, "big")
    if num == 0:
        return alphabet[0]
    chars = []
    while num > 0:
        num, rem = divmod(num, 32)
        chars.append(alphabet[rem])
    return "".join(reversed(chars))


__all__ = ["generate_uuid", "generate_ulid"]
