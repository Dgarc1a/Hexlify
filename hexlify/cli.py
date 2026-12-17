"""Command-line interface for Hexlify."""

import argparse
import sys
from pathlib import Path

from . import __version__
from .converter import read_binary_file
from .decoder import decode_hex_text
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
        description="Converte, descodifica e inspeciona ficheiros binários.",
        epilog=(
            "Na conversão reversa, INPUT pode ser uma string hexadecimal ou um ficheiro "
            "de texto com hexadecimal. --encoding ativa também a pré-visualização textual."
        ),
    )
    parser.add_argument("input", help="Ficheiro binário ou entrada hexadecimal (com --reverse).")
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
        "-r", "--reverse", action="store_true",
        help="Descodifica hexadecimal e grava os bytes originais.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        if args.reverse:
            if not args.output:
                parser.error("--output é obrigatório quando --reverse está ativo")

            input_path = Path(args.input)
            if input_path.is_file():
                hex_text = input_path.read_text(encoding="utf-8")
            else:
                hex_text = args.input

            binary_data = decode_hex_text(hex_text)
            Path(args.output).write_bytes(binary_data)
            print(f"Ficheiro binário criado: {args.output}", file=sys.stderr)
            return 0

        binary_data = read_binary_file(args.input)
        if args.show_ascii or args.encoding is not None:
            output_text = format_hexdump(
                binary_data,
                output_format=args.format,
                line_length=args.line_length,
                encoding=args.encoding or "ascii",
            )
        else:
            output_text = format_bytes(
                binary_data,
                output_format=args.format,
                line_length=args.line_length,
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
