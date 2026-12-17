# Changelog

All notable changes to Hexlify are documented in this file.

## [1.0.0] - 2026-12-16

### Added
- Stable 1.0.0 release metadata and CLI version reporting.
- Streaming file-based Shannon entropy analysis, including global and per-block measurements.
- GitHub Actions workflow to run the test suite on Python 3.10–3.13.
- Contributor and security-reporting guidance.

### Improved
- Prevent conversion output from overwriting its binary input.
- Prevent reverse-conversion output from overwriting its hexadecimal text input.
- Expanded project documentation and clarified operational limitations.

### Retained
- Hexadecimal conversion and reverse conversion.
- `slashx`, `0x`, `raw`, and `space` output formats.
- ASCII preview, encoding selection, printable-byte filtering, and terminal colorization.
- Offset-based binary comparison.
- Shannon entropy analysis.
- MD5, SHA-1, SHA-256, and SHA-512 calculation, verification, and comparison.

## [0.6.0]
- Added file hash calculation, verification, and comparison.

## [0.5.0]
- Added global and per-block Shannon entropy analysis.

## [0.4.0]
- Added offset-based binary file comparison.

## [0.3.0]
- Added printable-byte filtering and terminal colorization.

## [0.2.0]
- Added ASCII preview and configurable text encoding.

## [0.1.0]
- Initial modular release with hexadecimal conversion and reverse conversion.
