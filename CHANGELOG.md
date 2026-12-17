# Changelog

## 0.6.0 - 2026-12-13

### Added
- `--hash [ALGORITHM]` to calculate MD5, SHA-1, SHA-256, or SHA-512; omitting the algorithm calculates all four.
- Streaming file hashing with bounded memory use and a default 1 MiB read chunk.
- `--verify-hash ALGORITHM EXPECTED` to check a file against a known digest.
- `--compare-hash FILE1 FILE2` to compare file hashes, using SHA-256 by default.
- `--hash all` support in hash comparison mode.
- Plain-text report export with `--output`, including protections against overwriting input files.
- Exit status `0` for successful verification/matching and `1` for mismatches or operational hash errors.
- Automated tests for known digest vectors, empty files, chunked reads, malformed digests, matching/mismatching files, CLI behavior, and output safety.

### Security notes
- MD5 and SHA-1 are provided for legacy compatibility and identification workflows, not security-sensitive collision-resistant verification.
- SHA-256 is the default for comparing file hashes; SHA-256 and SHA-512 are recommended for modern integrity checks.
- A digest does not prove file origin or safety. Verification is meaningful only when the expected digest comes from a trusted source.

## 0.5.0 - 2026-12-13

### Added
- `--entropy` to calculate global Shannon entropy in bits per byte.
- Per-block Shannon entropy measurements, with byte offsets and block ranges.
- `--entropy-block-size BYTES` to configure block size (default: 256 bytes).
- Minimum, maximum, and average per-block entropy in the report.
- Optional terminal color for entropy values, with clean text output when `--output` is used.
- Automated tests for known entropy distributions, block boundaries, empty files, CLI behavior, and output safety.

### Behavior and interpretation
- Entropy is measured from the distribution of byte values and ranges from 0 to 8 bits per byte.
- Empty-file entropy is reported as N/A because there is no byte distribution to measure.
- Entropy is a statistical indicator only; it does not prove that content is encrypted, compressed, or malicious.
- Entropy analysis uses the original bytes and cannot be combined with filtering or text-preview options.

## 0.4.0 - 2026-12-13

### Added
- `--diff ORIGINAL MODIFIED` to compare binary files byte by byte at matching offsets.
- Per-difference reporting with offset, original byte, modified byte, and change type (`MODIFIED`, `ADDED`, or `REMOVED`).
- Summary counts for changed, added, and removed offsets, plus original and modified file sizes.
- Optional color highlighting in comparison reports, reusing `--color`.
- `--output` support for saving comparison reports as plain text.
- Sample binary files and automated tests covering identical files, modifications, size differences, CLI output, and overwrite protection.

### Behavior
- Comparison is offset-based and does not attempt to realign content after insertions or deletions.
- Comparison mode never modifies the two input files.
- Conversion and inspection-only options are rejected in comparison mode.

## 0.3.0 - 2026-12-13

### Added
- `--filter-nonprintable` to retain only printable 7-bit ASCII bytes (`0x20..0x7e`).
- `--color [auto|always|never]` for terminal highlighting.
- Dedicated colors for null (`0x00`), line feed (`0x0a`), carriage return (`0x0d`), and other non-printable bytes.
- Explicit warning with the number of removed bytes when filtering is enabled.
- Tests for filtering behavior, ANSI highlighting, and clean output-file handling.

### Safety and behavior
- ANSI escape sequences are not written to files selected with `--output`.
- Filtering does not modify the source file and cannot be combined with `--reverse`.
