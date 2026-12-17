"""Output formatting helpers for binary data."""

import codecs
from typing import Final

SUPPORTED_FORMATS: Final[tuple[str, ...]] = ("slashx", "0x", "raw", "space")

# ANSI SGR styles. Color is opt-in and is only used for terminal presentation.
_RESET = "\033[0m"
_COLORS: Final[dict[str, str]] = {
    "null": "\033[1;31m",       # 0x00: red
    "lf": "\033[1;33m",         # 0x0a: yellow
    "cr": "\033[1;36m",         # 0x0d: cyan
    "nonprintable": "\033[35m", # other non-printable bytes: magenta
}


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


def _byte_style(byte: int) -> str | None:
    """Select a visual style for notable byte values."""
    if byte == 0x00:
        return _COLORS["null"]
    if byte == 0x0A:
        return _COLORS["lf"]
    if byte == 0x0D:
        return _COLORS["cr"]
    if byte < 0x20 or byte > 0x7E:
        return _COLORS["nonprintable"]
    return None


def _format_chunk(
    chunk: bytes,
    output_format: str,
    color: bool = False,
) -> tuple[str, str]:
    """Return (plain_text, display_text), where display_text may contain ANSI."""
    plain_tokens: list[str] = []
    display_tokens: list[str] = []

    for byte in chunk:
        value = f"{byte:02x}"
        if output_format == "slashx":
            token = f"\\x{value}"
        elif output_format == "0x":
            token = f"0x{value}"
        else:
            token = value

        plain_tokens.append(token)
        style = _byte_style(byte) if color else None
        display_tokens.append(f"{style}{token}{_RESET}" if style else token)

    separator = "" if output_format in ("slashx", "raw") else " "
    return separator.join(plain_tokens), separator.join(display_tokens)


def format_bytes(
    data: bytes,
    output_format: str = "slashx",
    line_length: int = 16,
    color: bool = False,
) -> str:
    """Format bytes as hexadecimal text, optionally highlighting special bytes."""
    _validate_line_length(line_length)

    if output_format not in SUPPORTED_FORMATS:
        allowed = ", ".join(SUPPORTED_FORMATS)
        raise ValueError(f"formato inválido: {output_format!r}. Formatos disponíveis: {allowed}")

    lines: list[str] = []
    for offset in range(0, len(data), line_length):
        chunk = data[offset : offset + line_length]
        _, display_text = _format_chunk(chunk, output_format, color=color)
        lines.append(display_text)

    return "\n".join(lines)


def format_hexdump(
    data: bytes,
    output_format: str = "space",
    line_length: int = 16,
    encoding: str = "ascii",
    color: bool = False,
) -> str:
    """Format rows containing offset, hexadecimal bytes, and a text preview.

    The decoder is incremental so multibyte sequences (for example UTF-8
    characters) split across row boundaries are handled without introducing
    spurious replacement characters. A non-printable character is displayed
    as ``.``. With multibyte encodings, preview characters do not necessarily
    correspond one-to-one with source bytes.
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
        plain_hex, display_hex = _format_chunk(chunk, output_format, color=color)
        offset = row_index * line_length
        padding = " " * max(0, hex_width - len(plain_hex))
        lines.append(f"{offset:08x}  {display_hex}{padding}  |{preview}|")

    return "\n".join(lines)
