import argparse
import sys
from pathlib import Path

from config import Config
from graph import build_graph
from operations import dependency_order


def run(config: Config) -> None:
    graph = build_graph(config)
    root = next(iter(graph))
    order = [package for package in dependency_order(graph) if package != root]
    print('Порядок загрузки зависимостей:')
    if not order:
        print('(нет зависимостей)')
    for position, package in enumerate(order, start=1):
        print(f'{position}. {package}')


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
