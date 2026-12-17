"""Точка входа: python -m src.main -o выход.yaml < вход.conf.

Текст на учебном конфигурационном языке читается из стандартного
ввода. Результат в формате YAML записывается в файл, путь к которому
задан ключом -o.
"""

import argparse
import locale
import os
import sys
from typing import List

from src.errors import TranslationError
from src.evaluator import evaluate
from src.syntax import parse
from src.yaml_writer import to_yaml

FAILURE = 1
HINT = ("reading configuration from standard input; "
        "finish with Ctrl+Z and Enter (Windows) or Ctrl+D (Linux, macOS)")


def make_parser() -> argparse.ArgumentParser:
    """Описание ключей командной строки."""
    parser = argparse.ArgumentParser(
        prog="confyaml",
        description="Translate the training configuration language "
                    "from standard input to a YAML file.",
    )
    parser.add_argument(
        "-o", "--output", required=True, metavar="FILE",
        help="path to the output YAML file",
    )
    return parser


def decode(data: bytes) -> str:
    """Текст из байтов: UTF-8, иначе кодировка системы."""
    try:
        return data.decode("utf-8-sig")
    except UnicodeDecodeError:
        return data.decode(locale.getpreferredencoding(False), "replace")


def read_input() -> str:
    """Читает весь стандартный ввод."""
    if sys.stdin.isatty():
        print(HINT, file=sys.stderr)
    return decode(sys.stdin.buffer.read())


def translate(text: str) -> str:
    """Переводит текст конфигурации в YAML."""
    return to_yaml(evaluate(parse(text)).values)


def write_output(path: str, document: str) -> None:
    """Записывает YAML в файл, создавая папки."""
    folder = os.path.dirname(path)
    try:
        if folder:
            os.makedirs(folder, exist_ok=True)
        with open(path, "w", encoding="utf-8") as target:
            target.write(document)
    except OSError as error:
        raise TranslationError(f"cannot write {path}: {error}") from None


def run(arguments: List[str], text: str) -> int:
    """Транслирует text и пишет YAML в файл из ключа -o."""
    options = make_parser().parse_args(arguments)
    try:
        write_output(options.output, translate(text))
    except TranslationError as error:
        print(f"error: {error}", file=sys.stderr)
        return FAILURE
    print(f"saved: {options.output}")
    return 0


def main() -> None:
    """Запуск из командной строки."""
    options = make_parser().parse_args()
    sys.exit(run(["--output", options.output], read_input()))


if __name__ == "__main__":
    main()
