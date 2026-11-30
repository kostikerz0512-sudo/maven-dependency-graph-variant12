# Граф зависимостей Maven (Вариант №12)

Практическая работа по дисциплине «Конфигурационное управление».
Консольная программа строит граф зависимостей Java-пакетов по Maven POM.

## Возможности

- Настройка через TOML и проверка входных параметров.
- Чтение POM по HTTP(S) средствами стандартной библиотеки Python.
- Обход графа в ширину без рекурсии и обработка циклов.
- Тестовый режим с локальным графом.
- Вывод Mermaid и ASCII-дерева.

## Запуск

Требуется Python 3.11 или новее. Из корня репозитория:

```sh
python3 main.py examples/junit.toml
python3 main.py examples/commons-text.toml
python3 main.py examples/httpclient.toml
python3 main.py examples/diamond.toml
```

На Windows можно запустить демонстрационный граф из файла локально:

```bat
run.bat
run.bat examples\httpclient.toml
```

Программа печатает исходный текст диаграммы Mermaid в стандартный вывод.
При `ascii_tree = true` она дополнительно печатает ASCII-дерево в поток
диагностики, чтобы сохранять чистый Mermaid перенаправлением.

```sh
python3 main.py examples/httpclient.toml > httpclient.mmd
```

### Пример диаграммы для JUnit 4.13.2

```mermaid
flowchart LR
    n0["junit:junit:4.13.2"]
    n1["org.hamcrest:hamcrest-core:1.3"]
    n0 --> n1
```

[Три диаграммы, ASCII-деревья и результаты сравнения с Maven](comparison/graphs.md).

## Конфигурация

| Ключ | Значение |
| --- | --- |
| `package` | Координаты `groupId:artifactId` или имя из заглавных латинских букв в тестовом режиме |
| `repository` | HTTP(S)-адрес Maven-репозитория или путь к тестовому файлу относительно каталога конфигурации |
| `test_mode` | `true` для тестового графа, `false` для Maven |
| `version` | Строка с фиксированной версией пакета. В тестовом файле вершины определяются именами |
| `ascii_tree` | `true` включает текстовое дерево |

Для сетевых примеров нужен доступ к Maven Central. Если у Python на macOS
отсутствует доверенный набор сертификатов, например в установке с python.org,
можно указать системный файл сертификатов для конкретного запуска.

```sh
SSL_CERT_FILE=/etc/ssl/cert.pem python3 main.py examples/junit.toml
```

## Тестовый репозиторий

Вершина — ключ TOML, значение — массив имён её прямых зависимостей. Каждая
зависимость объявляется отдельным ключом, даже если у неё нет потомков.

```toml
A = ["B", "C"]
B = ["D"]
C = ["D"]
D = []
```

```sh
python3 main.py examples/diamond.toml
python3 main.py examples/cycle.toml
python3 main.py examples/single.toml
python3 main.py examples/invalid.toml
python3 main.py examples/invalid-mode.toml
```

Mermaid сохраняет все достижимые рёбра, включая циклы. В ASCII
`[cycle]` обозначает возврат к вершине текущей ветви, а `[shared]` —
ссылку на вершину, уже раскрытую в другой ветви. Ошибки конфигурации
и чтения данных возвращают код 1.

## Этапы

| Git-тег | Результат запуска |
| --- | --- |
| `stage-1` | Проверка TOML и печать всех параметров |
| `stage-2` | Печать прямых зависимостей, в том числе тестовых зависимостей из POM |
| `stage-3` | BFS без рекурсии и печать списка смежности |
| `stage-4` | Топологический порядок загрузки или диагностика цикла |
| `stage-5` | Диаграмма Mermaid и опциональное ASCII-дерево |

Из корня репозитория можно открыть любой этап в отдельном каталоге.

```sh
git log --oneline --decorate
git worktree add --detach ../dependency-stage-4 stage-4
(cd ../dependency-stage-4 && python3 main.py examples/diamond.toml)
```

[Сравнение порядка загрузки с Maven](comparison/order.md).

## Сверка графов

Maven нужен только для получения эталона. В каждом каталоге `comparison`
с POM лежит сохранённый результат Maven Dependency Plugin. Например,
для JUnit его можно обновить из корня репозитория.

```sh
mvn -B -ntp -f comparison/junit/pom.xml \
  org.apache.maven.plugins:maven-dependency-plugin:3.9.0:tree \
  -DoutputType=json -DoutputFile=maven-tree.json
python3 -m comparison.check
```

## Модель Maven

В итоговом графе показаны зависимости, доступные пакету-потребителю.
Учитываются области `compile` и `runtime`, исключения, опциональность,
родительские POM, свойства и базовый импорт BOM. При конфликте фиксированных
версий обход в ширину выбирает ближайшее объявление, а при равной глубине —
первое. Реализация рассчитана на опубликованные версии из одного
репозитория. Диапазоны версий, SNAPSHOT, активация профилей и полное
воспроизведение эффективной модели Maven за пределами реализованного
подмножества.
