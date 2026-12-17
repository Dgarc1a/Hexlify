# Usage Guide

## Check the installed version

```bash
python3 -m hexlify --version
# or, after installation:
hexlify --version
```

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

## Filter non-printable bytes

Use `--filter-nonprintable` to keep only printable 7-bit ASCII bytes (`0x20..0x7e`):

```bash
python3 -m hexlify examples/sample.bin --filter-nonprintable
```

For example, input bytes `41 00 42 0a 43 ff` become `41 42 43`. Hexlify reports how many bytes were removed on standard error.

**Important:** this option changes the byte sequence represented in the output. It does not alter the input file, but the filtered output is not an exact representation of the original file. It cannot be combined with `--reverse`.

## Colorize special bytes

Colorization is opt-in. The `--color` option accepts:

| Value | Behavior |
|---|---|
| `auto` | Use color only when standard output is a terminal. |
| `always` | Always emit ANSI color codes. |
| `never` | Never emit ANSI color codes. |

Examples:

```bash
python3 -m hexlify examples/sample.bin --color
python3 -m hexlify examples/sample.bin --color always --show-ascii
python3 -m hexlify examples/sample.bin --color never
```

The color scheme highlights null bytes (`0x00`) in red, line feeds (`0x0a`) in yellow, carriage returns (`0x0d`) in cyan, and other non-printable bytes in magenta. Other bytes retain the terminal's normal text color.

Color is automatically disabled when `--output` is used. Saved files therefore contain plain hexadecimal text without ANSI escape sequences.

## Compare two binary files

Use `--diff` followed by the original and modified file paths. Hexlify compares the files byte by byte at matching offsets and reports the offset, original value, modified value, and change type.

```bash
python3 -m hexlify --diff examples/original.bin examples/modified.bin
```

Example output (abbreviated):

```text
Binary comparison (offset-based)
Original:  examples/original.bin (15 bytes)
Modified:  examples/modified.bin (16 bytes)

Offset      Original  Modified  Change
----------  --------  --------  --------
0x0000000b      0x33      0x34  MODIFIED
0x0000000f        --      0x21  ADDED

Summary
  Different offsets: 2
  Modified:         1
  Added:            1
  Removed:          0
```

Save the report instead of printing it: 

```bash
python3 -m hexlify --diff examples/original.bin examples/modified.bin --output comparison.txt
```

Use `--color`, `--color always`, or `--color never` to control terminal highlighting. ANSI color codes are disabled when saving a report with `--output`.

**Comparison behavior:** Hexlify compares absolute offsets. If a byte is inserted or removed near the beginning of a file, subsequent bytes may also appear different because their offsets have shifted. The current comparison does not perform sequence alignment or identify insertion points. It never modifies either input file.

## Analyse Shannon entropy

Use `--entropy` to calculate the global Shannon entropy of a file and the entropy of consecutive, non-overlapping blocks. Values are expressed in bits per byte and range from 0 to 8. A block containing only one repeated byte has entropy 0; a block with all 256 byte values occurring equally has entropy 8.

```bash
python3 -m hexlify examples/entropy_demo.bin --entropy
```

The default block size is 256 bytes. Use `--entropy-block-size` to choose another positive block size:

```bash
python3 -m hexlify capture.bin --entropy --entropy-block-size 512
```

Example report (values shown for illustration):

```text
Shannon Entropy Analysis
File: capture.bin
File size: 600 bytes
Global entropy: 7.8123 bits/byte
Block size: 256 bytes

Per-block entropy:
Offset range                 Size   Entropy (bits/byte)
---------------------------  -----  -------------------
0x00000000-0x000000ff          256               7.9012
0x00000100-0x000001ff          256               7.8841
0x00000200-0x00000257           88               7.1023

Summary:
  Blocks analysed: 3
  Minimum block entropy: 7.1023 bits/byte
  Maximum block entropy: 7.9012 bits/byte
  Average block entropy: 7.6292 bits/byte
```

Save a report to a text file:

```bash
python3 -m hexlify capture.bin --entropy --output entropy-report.txt
```

Use `--color`, `--color always`, or `--color never` for terminal presentation. ANSI color sequences are never written to the report file. The output file cannot be the same as the input file.

**Interpretation:** entropy describes the distribution of byte values in the measured data. A low value can occur in repetitive or structured content; a high value can occur in compressed or encrypted content, but also in other data. Entropy alone cannot identify encryption, compression, malware, or intent. For small blocks, values can vary substantially because fewer bytes contribute to the measurement. Empty files have no byte distribution, so global entropy is shown as N/A.

File-based entropy analysis reads the source incrementally, accumulating a global byte histogram and processing consecutive blocks. Its memory use is bounded by the configured block size and read buffer, apart from the report data. Entropy analysis uses the original input bytes and cannot be combined with `--reverse`, `--filter-nonprintable`, `--show-ascii`, or `--encoding`. The conversion-only options `--format` and `--line-length` do not apply to entropy reports.

The included `examples/entropy_demo.bin` contains a repeated-byte block followed by a block containing every possible byte value once. Its expected report is saved as `examples/expected_entropy_output.txt`.

`--diff` can be combined with `--output` and `--color`. Conversion and inspection options such as `--reverse`, `--format`, `--line-length`, `--show-ascii`, `--encoding`, and `--filter-nonprintable` do not apply to comparison mode.

## Calculate file hashes

Use `--hash` to calculate a digest. Supported algorithms are `md5`, `sha1`, `sha256`, and `sha512`:

```bash
python3 -m hexlify examples/sample.bin --hash sha256
python3 -m hexlify examples/sample.bin --hash sha512
```

When `--hash` is supplied without an algorithm, Hexlify calculates all four supported hashes:

```bash
python3 -m hexlify examples/sample.bin --hash
```

Hashing uses streaming reads (1 MiB chunks by default), so Hexlify does not need to load the entire file into memory. To save the report as text:

```bash
python3 -m hexlify examples/sample.bin --hash sha256 --output hashes.txt
```

The output file cannot be the same as the input file. Colorization is only used in terminal output; saved reports contain no ANSI escape sequences.

## Verify a file against an expected hash

Use `--verify-hash` with an algorithm and its expected hexadecimal digest:

```bash
python3 -m hexlify examples/sample.bin --verify-hash sha256 <expected-digest>
```

The report displays the expected digest, the digest calculated from the file, and `MATCH` or `MISMATCH`. The command returns exit code `0` when the digest matches and `1` when it does not match or verification cannot be completed. Invalid algorithm names or malformed digest values are reported as errors.

You can save the verification result:

```bash
python3 -m hexlify examples/sample.bin --verify-hash sha256 <expected-digest> --output verification.txt
```

## Compare hashes of two files

Use `--compare-hash` to calculate and compare digests for two files. SHA-256 is the default:

```bash
python3 -m hexlify --compare-hash examples/original.bin examples/modified.bin
```

Choose a different algorithm:

```bash
python3 -m hexlify --compare-hash file1.bin file2.bin --hash sha512
```

Compare all supported algorithms:

```bash
python3 -m hexlify --compare-hash file1.bin file2.bin --hash all
```

Each algorithm reports `MATCH` or `DIFFERENT`. The command returns `0` only when the selected digest or digests match; otherwise it returns `1`. Save the report with `--output`:

```bash
python3 -m hexlify --compare-hash file1.bin file2.bin --output hash-comparison.txt
```

The output path cannot overwrite either input file. Hash comparison compares digests, not file metadata or file names.

**Security note:** MD5 and SHA-1 are included for backwards compatibility and legacy identification, but their collision weaknesses make them unsuitable when collision resistance is required. Prefer SHA-256 or SHA-512 for modern integrity checks. Hash equality does not prove the origin or safety of a file; use a trusted expected digest and a trustworthy source.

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

## Tests

```bash
python3 -m unittest discover -s tests -v
```


## Exit codes

| Exit code | Meaning |
|---|---|
| `0` | Operation completed successfully; hash verification/comparison matched where applicable. |
| `1` | Runtime error, or a hash verification/comparison did not match. |
| `2` | Invalid command-line arguments or incompatible options. |

## Input and output safety

Hexlify does not execute input files. Inspection commands do not modify source files. The CLI refuses an output path that resolves to an input file for conversion, reverse conversion, entropy, hash, and comparison workflows. Use a separate destination path for generated reports or binary output.

Conversion and offset-based binary comparison currently load their input data into memory. Hashing and file-based entropy analysis use incremental reads and are preferable when analysing very large files.
