"""Read and validate the application TOML file."""

import re
import tomllib
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlsplit

COMPONENT = re.compile(r'[A-Za-z0-9_][A-Za-z0-9_.+-]*')
COORDINATE = re.compile(r'[A-Za-z0-9_][A-Za-z0-9_.-]*')
TEST_NAME = re.compile(r'[A-Z]+')


class ConfigError(ValueError):
    pass


@dataclass(frozen=True)
class Config:
    package: str
    repository: str
    test_mode: bool
    version: str
    ascii_tree: bool

    @classmethod
    def read(cls, path: Path) -> 'Config':
        with path.open('rb') as stream:
            values = tomllib.load(stream)
        errors = []
        fields = {'package': str, 'repository': str, 'test_mode': bool,
                  'version': str, 'ascii_tree': bool}
        invalid = set()
        for key, expected in fields.items():
            value = values.get(key)
            if type(value) is not expected or (expected is str and not value.strip()):
                errors.append(f'{key}: требуется {"непустая строка" if expected is str else "true или false"}')
                invalid.add(key)
        for key in sorted(values.keys() - fields.keys()):
            errors.append(f'{key}: неизвестный параметр')

        test_mode = values.get('test_mode')
        if 'package' not in invalid and 'test_mode' not in invalid:
            package = values['package']
            if test_mode:
                if not TEST_NAME.fullmatch(package):
                    errors.append('package: ожидаются заглавные латинские буквы')
            else:
                parts = package.split(':')
                if len(parts) != 2 or not all(COORDINATE.fullmatch(part) for part in parts):
                    errors.append('package: ожидается groupId:artifactId')
        if 'version' not in invalid and not COMPONENT.fullmatch(values['version']):
            errors.append('version: ожидается фиксированная версия, например 1.2.3')

        if 'repository' not in invalid and 'test_mode' not in invalid:
            repository = values['repository']
            if test_mode:
                local = path.parent / repository
                try:
                    if not local.is_file():
                        errors.append(f'repository: файл не найден: {local}')
                    else:
                        values['repository'] = str(local.resolve())
                except (OSError, ValueError) as error:
                    errors.append(f'repository: {error}')
            else:
                try:
                    parsed = urlsplit(repository)
                    port = parsed.port
                    if (parsed.scheme not in ('http', 'https') or not parsed.hostname
                            or parsed.username is not None or parsed.password is not None
                            or parsed.query or parsed.fragment or port == 0
                            or any(char.isspace() or ord(char) < 32 for char in repository)):
                        raise ValueError()
                except ValueError:
                    errors.append('repository: ожидается HTTP(S)-адрес Maven-репозитория')
        if errors:
            raise ConfigError('\n'.join(errors))
        return cls(**values)
