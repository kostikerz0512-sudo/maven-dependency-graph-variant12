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

На этапе 3 программа печатает список смежности достижимых узлов. Тестовый
репозиторий — файл TOML вида `A = ["B", "C"]`. Путь к нему отсчитывается
от каталога конфигурации. Версия валидируется и используется только для Maven.

```sh
python3 main.py examples/diamond.toml
python3 main.py examples/cycle.toml
python3 main.py examples/single.toml
```

На этапе 4 основной режим печатает порядок загрузки. Результаты для
тестовых графов и сравнение с Maven приведены в [отчёте](comparison/order.md).
