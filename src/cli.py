"""Командный интерфейс преобразования конфигурации в YAML."""

import argparse
from pathlib import Path
import sys

import pyparsing as pp
import yaml

from .parser import translate


def main():
    """Прочитать файл UTF-8 и записать YAML или диагностику ошибки."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("-i", "--input", required=True, type=Path,
                        help="путь к конфигурации UTF-8")
    args = parser.parse_args()
    try:
        value = translate(args.input.read_text(encoding="utf-8"))
    except pp.ParseBaseException as error:
        print(f"Строка {error.lineno}, столбец {error.col}: {error.msg}",
              file=sys.stderr)
        return 1
    except (OSError, UnicodeError) as error:
        print(f"Ошибка чтения: {error}", file=sys.stderr)
        return 1
    sys.stdout.write(yaml.safe_dump(value, allow_unicode=True, sort_keys=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
