# Hexlify

**Hexlify** is a lightweight command-line utility for converting, decoding, and inspecting binary data. It is useful for developers, security practitioners, and researchers who need to represent byte sequences in common hexadecimal formats.

## Features

- Convert binary files to hexadecimal text.
- Choose between `slashx`, `0x`, `raw`, and `space` output formats.
- Configure the number of bytes represented per line.
- Save hexadecimal output to a file.
- Decode hexadecimal strings or text files back into binary files.
- Inspect files with offsets, hexadecimal bytes, and a printable-text preview.
- Select a text encoding for the preview, including UTF-8, ASCII, Latin-1, and CP1252.
- Filter output to printable 7-bit ASCII bytes (`0x20..0x7e`).
- Optionally colorize notable byte values in the terminal: null (`0x00`), line feed (`0x0a`), carriage return (`0x0d`), and other non-printable bytes.
- Compare two binary files by byte offset, reporting modified, added, and removed bytes.
- Calculate global and per-block Shannon entropy to inspect byte-distribution patterns.
- No runtime dependencies.

## Requirements

- Python 3.10 or newer

## Run from source

```bash
python3 -m hexlify --help
```

## Examples

Convert a binary file:

```bash
python3 -m hexlify examples/sample.bin
```

Choose an output format:

```bash
python3 -m hexlify examples/sample.bin --format space
```

Show a hexadecimal dump with an ASCII preview:

```bash
python3 -m hexlify examples/sample.bin --show-ascii
```

Use a different text encoding (this also enables the preview):

```bash
python3 -m hexlify examples/sample.bin --encoding utf-8
python3 -m hexlify examples/sample.bin --encoding latin-1 --line-length 8
```

Filter out bytes that are not printable 7-bit ASCII:

```bash
python3 -m hexlify examples/sample.bin --filter-nonprintable
```

> **Note:** filtering changes the represented byte sequence. It removes all bytes outside `0x20..0x7e`; it does not modify the source file. Do not use the filtered output when an exact byte-for-byte representation is required.

Highlight special bytes in the terminal:

```bash
python3 -m hexlify examples/sample.bin --color
python3 -m hexlify examples/sample.bin --color always --show-ascii
python3 -m hexlify examples/sample.bin --color never
```

Color is disabled automatically when writing to `--output`, so ANSI escape sequences are never added to saved text files.

Compare two binary files:

```bash
python3 -m hexlify --diff examples/original.bin examples/modified.bin
```

Save the comparison report to a text file:

```bash
python3 -m hexlify --diff examples/original.bin examples/modified.bin --output comparison.txt
```

Analyse Shannon entropy globally and in consecutive blocks (default: 256 bytes):

```bash
python3 -m hexlify examples/entropy_demo.bin --entropy
python3 -m hexlify examples/sample.bin --entropy --entropy-block-size 64
```

Save the entropy report as plain text:

```bash
python3 -m hexlify examples/sample.bin --entropy --output entropy-report.txt
```

Entropy is measured in bits per byte, from 0 to 8. Per-block values can help locate regions with different byte distributions. High entropy does not by itself prove that data is encrypted, compressed, or malicious. Empty files are reported as N/A.
The bundled `examples/entropy_demo.bin` is deliberately constructed with one block containing a repeated byte and a second block containing every possible byte value once; this demonstrates block entropies of 0 and 8 bits/byte.

The comparison is offset-based: each byte is compared with the byte at the same offset in the other file. Trailing bytes in the longer file are reported as added or removed. It does not attempt to realign bytes after insertions or deletions.

Decode a hexadecimal string:

```bash
python3 -m hexlify '\x41\x42\x43' --reverse --output decoded.bin
```

For the complete command reference, see [Usage Guide](docs/usage.md).

## Tests

```bash
python3 -m unittest discover -s tests -v
```

## License

This project is licensed under the MIT License. See [LICENSE](LICENSE).
