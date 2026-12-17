"""Byte-by-byte comparison helpers for binary files."""

from dataclasses import dataclass


@dataclass(frozen=True)
class ByteDifference:
    """A byte difference at a specific offset.

    ``None`` means that the corresponding file has no byte at this offset.
    """

    offset: int
    original: int | None
    modified: int | None
    kind: str


@dataclass(frozen=True)
class ComparisonResult:
    """Result of comparing two byte sequences by absolute offset."""

    original_size: int
    modified_size: int
    differences: tuple[ByteDifference, ...]

    @property
    def changed_count(self) -> int:
        return sum(item.kind == "modified" for item in self.differences)

    @property
    def added_count(self) -> int:
        return sum(item.kind == "added" for item in self.differences)

    @property
    def removed_count(self) -> int:
        return sum(item.kind == "removed" for item in self.differences)

    @property
    def identical(self) -> bool:
        return not self.differences


def compare_bytes(original: bytes, modified: bytes) -> ComparisonResult:
    """Compare two byte sequences at matching offsets.

    Differences are reported for every offset where the byte values differ,
    including offsets present in only one of the inputs. This is an
    offset-based comparison, not an insertion/deletion alignment algorithm.
    """
    differences: list[ByteDifference] = []
    max_size = max(len(original), len(modified))

    for offset in range(max_size):
        old_byte = original[offset] if offset < len(original) else None
        new_byte = modified[offset] if offset < len(modified) else None

        if old_byte == new_byte:
            continue

        if old_byte is None:
            kind = "added"
        elif new_byte is None:
            kind = "removed"
        else:
            kind = "modified"

        differences.append(
            ByteDifference(
                offset=offset,
                original=old_byte,
                modified=new_byte,
                kind=kind,
            )
        )

    return ComparisonResult(
        original_size=len(original),
        modified_size=len(modified),
        differences=tuple(differences),
    )


def _display_byte(value: int | None) -> str:
    return "--" if value is None else f"0x{value:02x}"


def format_diff_report(
    result: ComparisonResult,
    original_label: str = "original",
    modified_label: str = "modified",
    color: bool = False,
) -> str:
    """Render a human-readable report for a comparison result."""
    lines = [
        "Binary comparison (offset-based)",
        f"Original:  {original_label} ({result.original_size} bytes)",
        f"Modified:  {modified_label} ({result.modified_size} bytes)",
        "",
    ]

    if result.identical:
        lines.append("No differences found. The files are identical.")
    else:
        lines.extend(
            [
                "Offset      Original  Modified  Change",
                "----------  --------  --------  --------",
            ]
        )
        styles = {
            "modified": "\033[1;33m",  # yellow
            "added": "\033[1;32m",     # green
            "removed": "\033[1;31m",   # red
        }
        reset = "\033[0m"

        for difference in result.differences:
            status = difference.kind.upper()
            row = (
                f"0x{difference.offset:08x}  "
                f"{_display_byte(difference.original):>8}  "
                f"{_display_byte(difference.modified):>8}  "
                f"{status}"
            )
            if color:
                row = f"{styles[difference.kind]}{row}{reset}"
            lines.append(row)

    lines.extend(
        [
            "",
            "Summary",
            f"  Different offsets: {len(result.differences)}",
            f"  Modified:         {result.changed_count}",
            f"  Added:            {result.added_count}",
            f"  Removed:          {result.removed_count}",
        ]
    )
    return "\n".join(lines)
