"""Shannon entropy analysis for binary data."""

from __future__ import annotations

from collections import Counter
from pathlib import Path
from dataclasses import dataclass
from math import log2


@dataclass(frozen=True)
class EntropyBlock:
    """Entropy measurement for one contiguous block of bytes."""

    offset: int
    size: int
    entropy: float

    @property
    def end_offset(self) -> int:
        """Inclusive offset of the final byte in this block."""
        return self.offset + self.size - 1


@dataclass(frozen=True)
class EntropyReport:
    """Global and per-block entropy measurements for a byte sequence."""

    total_size: int
    global_entropy: float | None
    block_size: int
    blocks: tuple[EntropyBlock, ...]

    @property
    def minimum_block_entropy(self) -> float | None:
        return min((block.entropy for block in self.blocks), default=None)

    @property
    def maximum_block_entropy(self) -> float | None:
        return max((block.entropy for block in self.blocks), default=None)

    @property
    def average_block_entropy(self) -> float | None:
        if not self.blocks:
            return None
        return sum(block.entropy for block in self.blocks) / len(self.blocks)


def shannon_entropy(data: bytes) -> float | None:
    """Calculate Shannon entropy in bits per byte (0.0 to 8.0).

    An empty sequence has no probability distribution, so its entropy is
    reported as ``None`` rather than assigning it an artificial value.
    """
    if not data:
        return None

    total = len(data)
    frequencies = Counter(data)
    return -sum(
        (count / total) * log2(count / total)
        for count in frequencies.values()
    )


def _entropy_from_counts(frequencies: Counter[int], total: int) -> float | None:
    if total == 0:
        return None
    return -sum(
        (count / total) * log2(count / total)
        for count in frequencies.values()
    )


def analyze_entropy(data: bytes, block_size: int = 256) -> EntropyReport:
    """Calculate global Shannon entropy and entropy for consecutive blocks.

    Blocks are non-overlapping and begin at offset zero. The final block may
    contain fewer bytes than ``block_size``. The function does not modify data.
    """
    if not isinstance(block_size, int) or isinstance(block_size, bool) or block_size <= 0:
        raise ValueError("block_size tem de ser um número inteiro positivo")

    blocks = tuple(
        EntropyBlock(
            offset=offset,
            size=len(chunk),
            entropy=shannon_entropy(chunk) or 0.0,
        )
        for offset in range(0, len(data), block_size)
        for chunk in (data[offset : offset + block_size],)
    )

    return EntropyReport(
        total_size=len(data),
        global_entropy=shannon_entropy(data),
        block_size=block_size,
        blocks=blocks,
    )


def analyze_entropy_file(
    file_path: str | Path, block_size: int = 256, chunk_size: int = 1024 * 1024
) -> EntropyReport:
    """Analyse a file incrementally, keeping memory bounded by chunk/block size.

    The global histogram is accumulated across the whole file. Per-block
    histograms are calculated for consecutive, non-overlapping blocks.
    """
    if not isinstance(block_size, int) or isinstance(block_size, bool) or block_size <= 0:
        raise ValueError("block_size tem de ser um número inteiro positivo")
    if not isinstance(chunk_size, int) or isinstance(chunk_size, bool) or chunk_size <= 0:
        raise ValueError("chunk_size tem de ser um número inteiro positivo")

    global_counts: Counter[int] = Counter()
    blocks: list[EntropyBlock] = []
    total_size = 0
    pending = bytearray()

    with Path(file_path).open("rb") as source:
        while True:
            chunk = source.read(chunk_size)
            if not chunk:
                break
            global_counts.update(chunk)
            total_size += len(chunk)
            pending.extend(chunk)

            while len(pending) >= block_size:
                block = bytes(pending[:block_size])
                del pending[:block_size]
                blocks.append(
                    EntropyBlock(
                        offset=total_size - len(pending) - len(block),
                        size=len(block),
                        entropy=shannon_entropy(block) or 0.0,
                    )
                )

    if pending:
        block = bytes(pending)
        blocks.append(
            EntropyBlock(
                offset=total_size - len(block),
                size=len(block),
                entropy=shannon_entropy(block) or 0.0,
            )
        )

    return EntropyReport(
        total_size=total_size,
        global_entropy=_entropy_from_counts(global_counts, total_size),
        block_size=block_size,
        blocks=tuple(blocks),
    )


def _format_metric(value: float | None, color: bool) -> str:
    if value is None:
        return "N/A (empty file)"
    rendered = f"{value:.4f} bits/byte"
    return f"\033[1;33m{rendered}\033[0m" if color else rendered


def format_entropy_report(
    report: EntropyReport,
    file_path: str | None = None,
    color: bool = False,
) -> str:
    """Render an entropy report as plain text, optionally with ANSI colors."""
    lines = [
        "Shannon Entropy Analysis",
        f"File: {file_path if file_path is not None else '<memory>'}",
        f"File size: {report.total_size} bytes",
        f"Global entropy: {_format_metric(report.global_entropy, color)}",
        f"Block size: {report.block_size} bytes",
        "",
        "Per-block entropy:",
        "Offset range                 Size   Entropy (bits/byte)",
        "---------------------------  -----  -------------------",
    ]

    if report.blocks:
        for block in report.blocks:
            offset_range = f"0x{block.offset:08x}-0x{block.end_offset:08x}"
            plain_entropy = f"{block.entropy:>19.4f}"
            entropy_value = (
                f"\033[1;33m{plain_entropy}\033[0m" if color else plain_entropy
            )
            lines.append(f"{offset_range:<27}  {block.size:>5}  {entropy_value}")
    else:
        lines.append("(no blocks; the file is empty)")

    lines.extend(["", "Summary:", f"  Blocks analysed: {len(report.blocks)}"])
    if report.blocks:
        lines.extend(
            [
                f"  Minimum block entropy: {_format_metric(report.minimum_block_entropy, color)}",
                f"  Maximum block entropy: {_format_metric(report.maximum_block_entropy, color)}",
                f"  Average block entropy: {_format_metric(report.average_block_entropy, color)}",
            ]
        )
    else:
        lines.append("  Block statistics: N/A (empty file)")

    lines.extend(
        [
            "",
            "Note: entropy measures byte-distribution diversity; it does not prove that data is encrypted, compressed, or malicious.",
        ]
    )
    return "\n".join(lines)
