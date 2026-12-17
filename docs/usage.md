# Usage Guide

## Run without installing

From the repository root:

```bash
python3 -m hexlify --help
```

## Convert a binary file

```bash
python3 -m hexlify examples/sample.bin
```

The default output format is `slashx`:

```text
\x48\x45\x58\x6c\x69\x66\x79\x00\xff
```

## Choose an output format

```bash
python3 -m hexlify examples/sample.bin --format slashx
python3 -m hexlify examples/sample.bin --format 0x
python3 -m hexlify examples/sample.bin --format raw
python3 -m hexlify examples/sample.bin --format space
```

| Format | Example for bytes `AB` |
|---|---|
| `slashx` | `\x41\x42` |
| `0x` | `0x41 0x42` |
| `raw` | `4142` |
| `space` | `41 42` |

## Set bytes per line

```bash
python3 -m hexlify examples/sample.bin --line-length 8
```

## Save the text output

```bash
python3 -m hexlify examples/sample.bin --format slashx --output sample.hex
```

## Reverse: hexadecimal string to binary

Use single quotes around a `\x..` string so the shell passes the backslashes literally:

```bash
python3 -m hexlify '\x41\x42\x43' --reverse --output decoded.bin
```

The reverse decoder also accepts `0x`-prefixed, space-separated, and continuous hexadecimal text.

## Reverse: hexadecimal text file to binary

```bash
python3 -m hexlify sample.hex --reverse --output decoded.bin
```

The input text file is read as UTF-8. The output is written as raw bytes.

## Validate a round trip

```bash
python3 -m hexlify examples/sample.bin --output sample.hex
python3 -m hexlify sample.hex --reverse --output restored.bin
cmp examples/sample.bin restored.bin
```

No output from `cmp` means the files are identical.
