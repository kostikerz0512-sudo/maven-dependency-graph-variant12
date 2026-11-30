import argparse
import sys
from pathlib import Path

from config import Config
from graph import build_graph


def run(config: Config) -> None:
    for package, children in build_graph(config).items():
        print(f'{package} -> {", ".join(children) or "-"}')


def main() -> int:
    parser = argparse.ArgumentParser(description='Граф зависимостей Maven')
    parser.add_argument('config', type=Path, help='файл TOML')
    args = parser.parse_args()
    try:
        run(Config.read(args.config))
    except (OSError, ValueError) as error:
        print(f'Ошибка: {error}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
