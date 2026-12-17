"""Decode hexadecimal text into its original binary bytes."""

import re
from pathlib import Path

_PREFIX_PATTERN = re.compile(r"(?:\\x|0x)(?=[0-9a-fA-F]{2})", flags=re.IGNORECASE)


def decode_hex_text(hex_text: str) -> bytes:
    """Decode common hexadecimal representations into bytes.

    Accepted examples include ``\\x41\\x42``, ``0x41 0x42``, ``41 42``
    and ``4142``. Whitespace and line breaks are accepted.
    """
    normalized = _PREFIX_PATTERN.sub("", hex_text)
    try:
        return bytes.fromhex(normalized)
    except ValueError as exc:
        raise ValueError(
            "entrada hexadecimal inválida; verifica os dígitos e os separadores"
        ) from exc


def decode_hex_file(file_path: str | Path, encoding: str = "utf-8") -> bytes:
    """Read a text file containing hexadecimal data and decode it."""
    text = Path(file_path).read_text(encoding=encoding)
    return decode_hex_text(text)
