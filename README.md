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
