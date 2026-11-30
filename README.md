# Граф зависимостей Maven

Вариант 12. Требуется Python 3.11 или новее.

Этап 1 печатает параметры TOML и сообщает об ошибках конфигурации.

```sh
python3 main.py examples/junit.toml
python3 main.py examples/invalid.toml
```

Для проверки ошибки `test_mode` замените `false` на строку `"false"` в примере.

Этап 2 скачивает POM по координатам из TOML и печатает прямые зависимости.

```sh
python3 main.py examples/junit.toml
```
