"""Streaming file hashing, hash verification, and hash comparison."""

from __future__ import annotations

import hashlib
import hmac
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

SUPPORTED_HASHES = ("md5", "sha1", "sha256", "sha512")
DEFAULT_HASH = "sha256"
DEFAULT_CHUNK_SIZE = 1024 * 1024


@dataclass(frozen=True)
class HashValue:
    """Digest value for one algorithm."""

    algorithm: str
    digest: str


@dataclass(frozen=True)
class HashVerification:
    """Result of checking a file digest against an expected value."""

    algorithm: str
    expected: str
    actual: str
    matches: bool


@dataclass(frozen=True)
class HashComparison:
    """Comparison of two file digests using the same algorithm."""

    algorithm: str
    first_digest: str
    second_digest: str
    matches: bool


def _normalise_algorithms(algorithms: Iterable[str]) -> tuple[str, ...]:
    names = tuple(dict.fromkeys(name.lower() for name in algorithms))
    if not names:
        raise ValueError("indica pelo menos um algoritmo de hash")

    unsupported = [name for name in names if name not in SUPPORTED_HASHES]
    if unsupported:
        choices = ", ".join(SUPPORTED_HASHES)
        raise ValueError(
            f"algoritmo(s) não suportado(s): {', '.join(unsupported)}; "
            f"escolhe entre: {choices}"
        )
    return names


def _validate_chunk_size(chunk_size: int) -> None:
    if not isinstance(chunk_size, int) or isinstance(chunk_size, bool) or chunk_size <= 0:
        raise ValueError("chunk_size tem de ser um número inteiro positivo")


def calculate_file_hashes(
    file_path: str | Path,
    algorithms: Iterable[str] = (DEFAULT_HASH,),
    chunk_size: int = DEFAULT_CHUNK_SIZE,
) -> tuple[HashValue, ...]:
    """Calculate one or more file digests using bounded-memory streaming.

    The file is read once in chunks and each selected hash object is updated
    with the same bytes. No source file is modified.
    """
    names = _normalise_algorithms(algorithms)
    _validate_chunk_size(chunk_size)

    try:
        hashers = {name: hashlib.new(name) for name in names}
    except (ValueError, TypeError) as exc:
        raise ValueError(f"o algoritmo de hash não está disponível: {exc}") from exc

    with Path(file_path).open("rb") as source:
        while True:
            chunk = source.read(chunk_size)
            if not chunk:
                break
            for hasher in hashers.values():
                hasher.update(chunk)

    return tuple(HashValue(name, hasher.hexdigest()) for name, hasher in hashers.items())


def verify_file_hash(
    file_path: str | Path,
    algorithm: str,
    expected_digest: str,
    chunk_size: int = DEFAULT_CHUNK_SIZE,
) -> HashVerification:
    """Calculate and verify a file digest against an expected hexadecimal digest."""
    name = _normalise_algorithms((algorithm,))[0]
    _validate_chunk_size(chunk_size)

    if not isinstance(expected_digest, str):
        raise ValueError("o hash esperado tem de ser uma string hexadecimal")

    expected = expected_digest.strip().lower()
    digest_size = hashlib.new(name).digest_size
    if len(expected) != digest_size * 2 or re.fullmatch(r"[0-9a-f]+", expected) is None:
        raise ValueError(
            f"hash esperado inválido para {name.upper()}: são necessários "
            f"{digest_size * 2} caracteres hexadecimais"
        )

    actual = calculate_file_hashes(file_path, (name,), chunk_size)[0].digest
    return HashVerification(
        algorithm=name,
        expected=expected,
        actual=actual,
        matches=hmac.compare_digest(actual, expected),
    )


def compare_file_hashes(
    first_path: str | Path,
    second_path: str | Path,
    algorithms: Iterable[str] = (DEFAULT_HASH,),
    chunk_size: int = DEFAULT_CHUNK_SIZE,
) -> tuple[HashComparison, ...]:
    """Compare file digests for the requested algorithms."""
    names = _normalise_algorithms(algorithms)
    first = dict(
        (item.algorithm, item.digest)
        for item in calculate_file_hashes(first_path, names, chunk_size)
    )
    second = dict(
        (item.algorithm, item.digest)
        for item in calculate_file_hashes(second_path, names, chunk_size)
    )
    return tuple(
        HashComparison(
            algorithm=name,
            first_digest=first[name],
            second_digest=second[name],
            matches=hmac.compare_digest(first[name], second[name]),
        )
        for name in names
    )


def format_hash_report(
    results: Iterable[HashValue],
    file_path: str,
    file_size: int,
    color: bool = False,
) -> str:
    """Format one or more digests as a plain-text or ANSI-colored report."""
    lines = [
        "File Hash Analysis",
        f"File: {file_path} ({file_size} bytes)",
        "",
    ]
    for result in results:
        digest = result.digest
        if color:
            digest = f"\033[1;36m{digest}\033[0m"
        lines.append(f"{result.algorithm.upper():<7} {digest}")

    lines.extend(
        [
            "",
            "Note: MD5 and SHA-1 are supported for legacy compatibility, but are not recommended for security-sensitive integrity verification.",
            "Recommendation: use SHA-256 or SHA-512 when a modern cryptographic hash is required.",
        ]
    )
    return "\n".join(lines)


def format_verification_report(
    result: HashVerification,
    file_path: str,
    color: bool = False,
) -> str:
    """Format a digest verification result."""
    status = "MATCH" if result.matches else "MISMATCH"
    if color:
        style = "\033[1;32m" if result.matches else "\033[1;31m"
        status = f"{style}{status}\033[0m"

    return "\n".join(
        [
            "Hash Verification",
            f"File: {file_path}",
            f"Algorithm: {result.algorithm.upper()}",
            f"Expected: {result.expected}",
            f"Actual:   {result.actual}",
            f"Result:   {status}",
        ]
    )


def format_hash_comparison_report(
    comparisons: Iterable[HashComparison],
    first_path: str,
    second_path: str,
    color: bool = False,
) -> str:
    """Format hash comparisons for two files."""
    results = tuple(comparisons)
    lines = [
        "File Hash Comparison",
        f"File 1: {first_path}",
        f"File 2: {second_path}",
        "",
    ]
    for result in results:
        status = "MATCH" if result.matches else "DIFFERENT"
        if color:
            style = "\033[1;32m" if result.matches else "\033[1;31m"
            status = f"{style}{status}\033[0m"
        lines.extend(
            [
                f"Algorithm: {result.algorithm.upper()}",
                f"  File 1: {result.first_digest}",
                f"  File 2: {result.second_digest}",
                f"  Result: {status}",
            ]
        )
    return "\n".join(lines)
