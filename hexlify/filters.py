"""Byte filtering helpers used by the Hexlify CLI."""


def filter_nonprintable_bytes(data: bytes) -> tuple[bytes, int]:
    """Keep printable 7-bit ASCII bytes and return (filtered, removed_count).

    Printable ASCII is defined as the inclusive byte range 0x20..0x7e. This
    deliberately removes control bytes, DEL, and bytes above 0x7e.
    """
    filtered = bytes(byte for byte in data if 0x20 <= byte <= 0x7e)
    return filtered, len(data) - len(filtered)
