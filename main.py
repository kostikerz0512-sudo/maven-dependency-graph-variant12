import argparse
import sys
from pathlib import Path

from config import Config
from graph import build_graph
from render import ascii_tree, mermaid


def run(config: Config) -> None:
    graph = build_graph(config)
    print(mermaid(graph))
    if config.ascii_tree:
        print(file=sys.stderr)
        print(ascii_tree(graph), file=sys.stderr)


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
