"""Output formatting helpers for binary data."""

from typing import Final

SUPPORTED_FORMATS: Final[tuple[str, ...]] = ("slashx", "0x", "raw", "space")


def format_bytes(data: bytes, output_format: str = "slashx", line_length: int = 16) -> str:
    """Format bytes as hexadecimal text.

    ``line_length`` is the maximum number of source bytes represented per line.
    An empty byte sequence produces an empty string.
    """
    if line_length <= 0:
        raise ValueError("line_length tem de ser um número inteiro positivo")

    if output_format not in SUPPORTED_FORMATS:
        allowed = ", ".join(SUPPORTED_FORMATS)
        raise ValueError(f"formato inválido: {output_format!r}. Formatos disponíveis: {allowed}")

    lines: list[str] = []
    for offset in range(0, len(data), line_length):
        chunk = data[offset : offset + line_length]
        values = [f"{byte:02x}" for byte in chunk]

        if output_format == "slashx":
            line = "".join(f"\\x{value}" for value in values)
        elif output_format == "0x":
            line = " ".join(f"0x{value}" for value in values)
        elif output_format == "raw":
            line = "".join(values)
        else:  # space
            line = " ".join(values)

        lines.append(line)

    return "\n".join(lines)
