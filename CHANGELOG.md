# Changelog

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
