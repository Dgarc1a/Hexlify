# Hexlify

Hexlify is a small command-line utility for converting binary files to hexadecimal representations and decoding hexadecimal text back into binary files.

## Requirements

- Python 3.10 or newer
- No runtime dependencies

## Run from source

```bash
python3 -m hexlify --help
```

## Examples

```bash
python3 -m hexlify sample.bin
python3 -m hexlify sample.bin --format 0x
python3 -m hexlify sample.bin --format raw --line-length 8 -o sample.hex
python3 -m hexlify '\x41\x42\x43' --reverse -o decoded.bin
python3 -m hexlify sample.hex --reverse -o decoded.bin
```

Supported formats: `slashx` (default), `0x`, `raw`, and `space`.

For more examples, see [Usage Guide](docs/usage.md).

## Tests

```bash
python3 -m unittest discover -s tests -v
```
