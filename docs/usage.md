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

The default format is `slashx`. Supported formats are:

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

## Save the hexadecimal output

```bash
python3 -m hexlify examples/sample.bin --format slashx --output sample.hex
```

## Inspect with an ASCII preview

Use `--show-ascii` to display the byte offset, hexadecimal representation, and a printable-text preview on each row:

```bash
python3 -m hexlify examples/sample.bin --show-ascii
```

Example output for bytes `48 65 6c 6c 6f 00 ff`:

```text
00000000  48 65 6c 6c 6f 00 ff                           |Hello..|
```

Non-printable bytes and invalid sequences are shown as dots (`.`). This preview is for inspection only; it does not modify the source bytes.

## Select a text encoding

`--encoding` selects the character encoding used by the preview. Supplying it also activates the preview, so `--show-ascii` is not required in this case.

```bash
python3 -m hexlify examples/sample.bin --encoding ascii
python3 -m hexlify examples/sample.bin --encoding utf-8
python3 -m hexlify examples/sample.bin --encoding latin-1
python3 -m hexlify examples/sample.bin --encoding cp1252
```

The default preview encoding is ASCII. Common Python codec names are accepted. An unknown encoding produces an error. With multibyte encodings such as UTF-8, one character may span multiple bytes; therefore the preview characters do not necessarily align one-to-one with hexadecimal byte positions. Hexadecimal output always preserves the original bytes.

## Reverse: hexadecimal string to binary

Use single quotes around a `\\x..` string so the shell passes the backslashes literally:

```bash
python3 -m hexlify '\\x41\\x42\\x43' --reverse --output decoded.bin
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

## Tests

```bash
python3 -m unittest discover -s tests -v
```
