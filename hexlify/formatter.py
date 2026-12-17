"""Output formatting helpers for binary data."""

import codecs
from typing import Final

SUPPORTED_FORMATS: Final[tuple[str, ...]] = ("slashx", "0x", "raw", "space")


def _validate_line_length(line_length: int) -> None:
    if line_length <= 0:
        raise ValueError("line_length tem de ser um número inteiro positivo")


def _hex_line_width(line_length: int, output_format: str) -> int:
    """Return the width reserved for a full hexadecimal row."""
    if output_format == "slashx":
        return 4 * line_length
    if output_format == "0x":
        return 5 * line_length - 1
    if output_format == "raw":
        return 2 * line_length
    return 3 * line_length - 1


def format_bytes(data: bytes, output_format: str = "slashx", line_length: int = 16) -> str:
    """Format bytes as hexadecimal text.

    ``line_length`` is the maximum number of source bytes represented per line.
    An empty byte sequence produces an empty string.
    """
    _validate_line_length(line_length)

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


def format_hexdump(
    data: bytes,
    output_format: str = "space",
    line_length: int = 16,
    encoding: str = "ascii",
) -> str:
    """Format bytes as rows containing offset, hexadecimal data, and text preview.

    The decoder is incremental so multibyte sequences (for example UTF-8
    characters) split across row boundaries are handled without introducing
    spurious replacement characters. A non-printable character is displayed
    as ``.``. With multibyte encodings, the preview is decoded text and its
    character positions do not necessarily correspond one-to-one with bytes.
    """
    _validate_line_length(line_length)
    if output_format not in SUPPORTED_FORMATS:
        allowed = ", ".join(SUPPORTED_FORMATS)
        raise ValueError(f"formato inválido: {output_format!r}. Formatos disponíveis: {allowed}")

    try:
        decoder_factory = codecs.getincrementaldecoder(encoding)
    except LookupError as exc:
        raise LookupError(f"codificação desconhecida: {encoding!r}") from exc

    if not data:
        return ""

    decoder = decoder_factory(errors="replace")
    hex_width = _hex_line_width(line_length, output_format)
    chunks = [data[offset : offset + line_length] for offset in range(0, len(data), line_length)]
    lines: list[str] = []

    for row_index, chunk in enumerate(chunks):
        is_last = row_index == len(chunks) - 1
        decoded_text = decoder.decode(chunk, final=is_last)
        preview = "".join(
            "." if character == "\ufffd" or not character.isprintable() else character
            for character in decoded_text
        )
        hex_text = format_bytes(chunk, output_format=output_format, line_length=line_length)
        offset = row_index * line_length
        lines.append(f"{offset:08x}  {hex_text:<{hex_width}}  |{preview}|")

    return "\n".join(lines)
