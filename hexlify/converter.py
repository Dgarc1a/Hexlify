"""Read binary files and convert their contents to formatted hex text."""

from pathlib import Path

from .formatter import format_bytes


def read_binary_file(file_path: str | Path) -> bytes:
    """Read a file without altering its binary contents."""
    return Path(file_path).read_bytes()


def convert_file(
    file_path: str | Path,
    output_format: str = "slashx",
    line_length: int = 16,
) -> str:
    """Convert a binary file to a formatted hexadecimal string."""
    data = read_binary_file(file_path)
    return format_bytes(data, output_format=output_format, line_length=line_length)
