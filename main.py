import argparse
import sys
from pathlib import Path

from config import Config
from maven import MavenRepository, checked_artifact


def run(config: Config) -> None:
    if config.test_mode:
        raise ValueError('локальный тестовый режим появится на этапе 3')
    root = checked_artifact(*config.package.split(':'), config.version)
    for dependency in MavenRepository(config.repository).direct(root):
        scope = dependency.scope or 'compile'
        optional = ', optional' if dependency.optional else ''
        print(f'{":".join(dependency.artifact)} ({scope}{optional})')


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
