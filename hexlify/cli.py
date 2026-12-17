"""Command-line interface for Hexlify."""

import argparse
import sys
from pathlib import Path

from . import __version__
from .converter import read_binary_file
from .decoder import decode_hex_text
from .diff import compare_bytes, format_diff_report
from .entropy import analyze_entropy_file, format_entropy_report
from .filters import filter_nonprintable_bytes
from .hashes import (
    DEFAULT_HASH,
    SUPPORTED_HASHES,
    calculate_file_hashes,
    compare_file_hashes,
    format_hash_comparison_report,
    format_hash_report,
    format_verification_report,
    verify_file_hash,
)
from .formatter import SUPPORTED_FORMATS, format_bytes, format_hexdump


def positive_int(value: str) -> int:
    """argparse type that accepts only positive integers."""
    try:
        number = int(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("introduz um número inteiro") from exc
    if number <= 0:
        raise argparse.ArgumentTypeError("o valor tem de ser maior que zero")
    return number


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="hexlify",
        description="Converte, descodifica, calcula hashes e inspeciona ficheiros binários.",
        epilog=(
            "Na conversão reversa, INPUT pode ser uma string hexadecimal ou um ficheiro "
            "de texto com hexadecimal. --encoding ativa também a pré-visualização textual. "
            "--hash calcula digests; --verify-hash verifica um digest conhecido."
        ),
    )
    parser.add_argument(
        "input", nargs="?",
        help="Ficheiro binário ou entrada hexadecimal (com --reverse). Não usar com --diff ou --compare-hash.",
    )
    parser.add_argument(
        "--diff", nargs=2, metavar=("ORIGINAL", "MODIFIED"),
        help="Compara dois ficheiros binários byte a byte, indicando offsets e diferenças.",
    )
    parser.add_argument("-o", "--output", help="Ficheiro onde guardar o resultado.")
    parser.add_argument(
        "-l", "--line-length", type=positive_int, default=16,
        help="Número de bytes representados por linha (padrão: 16).",
    )
    parser.add_argument(
        "--format", choices=SUPPORTED_FORMATS, default="slashx",
        help="Formato hexadecimal: slashx, 0x, raw ou space (padrão: slashx).",
    )
    parser.add_argument(
        "--show-ascii", action="store_true",
        help="Mostra offset, hexadecimal e pré-visualização de texto lado a lado.",
    )
    parser.add_argument(
        "--encoding", metavar="NAME",
        help=(
            "Codificação da pré-visualização textual (ex.: ascii, utf-8, latin-1, "
            "cp1252). A sua utilização ativa a pré-visualização."
        ),
    )
    parser.add_argument(
        "--filter-nonprintable", action="store_true",
        help="Remove bytes fora do intervalo ASCII imprimível (0x20..0x7e) antes da formatação.",
    )
    parser.add_argument(
        "--color", nargs="?", choices=("auto", "always", "never"), const="auto", default="never",
        metavar="WHEN",
        help="Coloriza bytes especiais no terminal: auto, always ou never (padrão: never).",
    )
    parser.add_argument(
        "--entropy", action="store_true",
        help="Calcula a entropia de Shannon global e por blocos do ficheiro.",
    )
    parser.add_argument(
        "--entropy-block-size", type=positive_int, default=None, metavar="BYTES",
        help="Tamanho dos blocos para a análise de entropia (padrão: 256 bytes).",
    )
    parser.add_argument(
        "--hash", nargs="?", const="all", choices=(*SUPPORTED_HASHES, "all"),
        metavar="ALGORITHM",
        help="Calcula um hash (md5, sha1, sha256, sha512); sem valor, calcula todos.",
    )
    parser.add_argument(
        "--verify-hash", nargs=2, metavar=("ALGORITHM", "EXPECTED"),
        help="Verifica o hash esperado de INPUT, por exemplo: --verify-hash sha256 <digest>.",
    )
    parser.add_argument(
        "--compare-hash", nargs=2, metavar=("FILE1", "FILE2"),
        help="Compara os hashes de dois ficheiros; usa SHA-256 por padrão ou --hash.",
    )
    parser.add_argument(
        "-r", "--reverse", action="store_true",
        help="Descodifica hexadecimal e grava os bytes originais.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        if args.diff:
            if args.input is not None:
                parser.error("não forneças INPUT posicional quando usares --diff")
            if (args.reverse or args.filter_nonprintable or args.show_ascii
                    or args.encoding is not None or args.entropy or args.entropy_block_size is not None
                    or args.hash is not None or args.verify_hash or args.compare_hash):
                parser.error(
                    "--diff não pode ser combinado com opções de conversão, entropia ou hash"
                )
            if args.format != "slashx" or args.line_length != 16:
                parser.error("--format e --line-length não se aplicam ao modo --diff")

            original_path = Path(args.diff[0])
            modified_path = Path(args.diff[1])
            original_data = read_binary_file(original_path)
            modified_data = read_binary_file(modified_path)
            comparison = compare_bytes(original_data, modified_data)

            if args.output:
                output_path = Path(args.output)
                resolved_output = output_path.resolve()
                if resolved_output in (original_path.resolve(), modified_path.resolve()):
                    parser.error("--output não pode substituir um dos ficheiros comparados")
                report = format_diff_report(
                    comparison, str(original_path), str(modified_path), color=False
                )
                output_path.write_text(report + "\n", encoding="utf-8")
                print(f"Relatório guardado em: {output_path}", file=sys.stderr)
            else:
                use_color = args.color == "always" or (
                    args.color == "auto" and sys.stdout.isatty()
                )
                report = format_diff_report(
                    comparison, str(original_path), str(modified_path), color=use_color
                )
                print(report)
            return 0

        if args.compare_hash:
            if args.input is not None:
                parser.error("não forneças INPUT posicional quando usares --compare-hash")
            if args.verify_hash:
                parser.error("--compare-hash não pode ser combinado com --verify-hash")
            if (args.reverse or args.filter_nonprintable or args.show_ascii
                    or args.encoding is not None or args.entropy or args.entropy_block_size is not None):
                parser.error("--compare-hash não pode ser combinado com opções de conversão ou entropia")
            if args.format != "slashx" or args.line_length != 16:
                parser.error("--format e --line-length não se aplicam ao modo --compare-hash")

            first_path, second_path = (Path(item) for item in args.compare_hash)
            algorithms = SUPPORTED_HASHES if args.hash == "all" else (args.hash or DEFAULT_HASH,)
            comparisons = compare_file_hashes(first_path, second_path, algorithms)
            use_color = args.color == "always" or (
                args.color == "auto" and sys.stdout.isatty()
            )
            if args.output:
                output_path = Path(args.output)
                if output_path.resolve() in (first_path.resolve(), second_path.resolve()):
                    parser.error("--output não pode substituir um dos ficheiros comparados")
                report = format_hash_comparison_report(
                    comparisons, str(first_path), str(second_path), color=False
                )
                output_path.write_text(report + "\n", encoding="utf-8")
                print(f"Relatório de comparação de hashes guardado em: {output_path}", file=sys.stderr)
            else:
                report = format_hash_comparison_report(
                    comparisons, str(first_path), str(second_path), color=use_color
                )
                print(report)
            return 0 if all(item.matches for item in comparisons) else 1

        if args.input is None:
            if args.hash is not None or args.verify_hash:
                parser.error("INPUT é obrigatório para calcular ou verificar hashes")
            parser.error("INPUT é obrigatório, exceto quando --diff ou --compare-hash é utilizado")

        if args.hash is not None or args.verify_hash:
            if args.hash is not None and args.verify_hash:
                parser.error("usa --hash ou --verify-hash; não ambos")
            if (args.reverse or args.filter_nonprintable or args.show_ascii
                    or args.encoding is not None or args.entropy or args.entropy_block_size is not None):
                parser.error("as opções de hash não podem ser combinadas com opções de conversão ou entropia")
            if args.format != "slashx" or args.line_length != 16:
                parser.error("--format e --line-length não se aplicam à análise de hashes")

            input_path = Path(args.input)
            use_color = args.color == "always" or (
                args.color == "auto" and sys.stdout.isatty()
            )
            if args.output:
                output_path = Path(args.output)
                if output_path.resolve() == input_path.resolve():
                    parser.error("--output não pode substituir o ficheiro analisado")
                use_color = False

            if args.verify_hash:
                algorithm, expected = args.verify_hash
                verification = verify_file_hash(input_path, algorithm, expected)
                report = format_verification_report(
                    verification, str(input_path), color=use_color
                )
                exit_code = 0 if verification.matches else 1
            else:
                algorithms = SUPPORTED_HASHES if args.hash == "all" else (args.hash,)
                results = calculate_file_hashes(input_path, algorithms)
                report = format_hash_report(
                    results,
                    file_path=str(input_path),
                    file_size=input_path.stat().st_size,
                    color=use_color,
                )
                exit_code = 0

            if args.output:
                output_path.write_text(report + "\n", encoding="utf-8")
                print(f"Relatório de hashes guardado em: {output_path}", file=sys.stderr)
            else:
                print(report)
            return exit_code

        if args.entropy_block_size is not None and not args.entropy:
            parser.error("--entropy-block-size requer --entropy")

        if args.entropy:
            if args.reverse or args.filter_nonprintable or args.show_ascii or args.encoding is not None:
                parser.error(
                    "--entropy não pode ser combinado com --reverse, --filter-nonprintable, "
                    "--show-ascii ou --encoding"
                )
            if args.format != "slashx" or args.line_length != 16:
                parser.error("--format e --line-length não se aplicam ao modo --entropy")

            input_path = Path(args.input)
            block_size = args.entropy_block_size or 256
            entropy_result = analyze_entropy_file(input_path, block_size=block_size)

            use_color = args.color == "always" or (
                args.color == "auto" and sys.stdout.isatty()
            )
            if args.output:
                output_path = Path(args.output)
                if output_path.resolve() == input_path.resolve():
                    parser.error("--output não pode substituir o ficheiro analisado")
                report = format_entropy_report(
                    entropy_result, file_path=str(input_path), color=False
                )
                output_path.write_text(report + "\n", encoding="utf-8")
                print(f"Relatório de entropia guardado em: {output_path}", file=sys.stderr)
            else:
                report = format_entropy_report(
                    entropy_result, file_path=str(input_path), color=use_color
                )
                print(report)
            return 0

        if args.reverse:
            if args.filter_nonprintable:
                parser.error("--filter-nonprintable não pode ser usado com --reverse")
            if not args.output:
                parser.error("--output é obrigatório quando --reverse está ativo")

            input_path = Path(args.input)
            output_path = Path(args.output)
            if input_path.is_file() and output_path.resolve() == input_path.resolve():
                parser.error("--output não pode substituir o ficheiro hexadecimal de entrada")
            if input_path.is_file():
                hex_text = input_path.read_text(encoding="utf-8")
            else:
                hex_text = args.input

            binary_data = decode_hex_text(hex_text)
            output_path.write_bytes(binary_data)
            print(f"Ficheiro binário criado: {args.output}", file=sys.stderr)
            return 0

        input_path = Path(args.input)
        if args.output and Path(args.output).resolve() == input_path.resolve():
            parser.error("--output não pode substituir o ficheiro binário de entrada")

        binary_data = read_binary_file(input_path)
        if args.filter_nonprintable:
            binary_data, removed_count = filter_nonprintable_bytes(binary_data)
            print(
                f"Filtro ASCII imprimível: {removed_count} byte(s) removido(s).",
                file=sys.stderr,
            )

        use_color = args.color == "always" or (args.color == "auto" and sys.stdout.isatty())
        # Never write ANSI escape sequences into output files.
        if args.output:
            use_color = False

        if args.show_ascii or args.encoding is not None:
            output_text = format_hexdump(
                binary_data,
                output_format=args.format,
                line_length=args.line_length,
                encoding=args.encoding or "ascii",
                color=use_color,
            )
        else:
            output_text = format_bytes(
                binary_data,
                output_format=args.format,
                line_length=args.line_length,
                color=use_color,
            )

        if args.output:
            Path(args.output).write_text(output_text, encoding="utf-8")
            print(f"Saída guardada em: {args.output}", file=sys.stderr)
        else:
            print(output_text)

        return 0

    except (OSError, ValueError, LookupError) as exc:
        print(f"hexlify: erro: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
