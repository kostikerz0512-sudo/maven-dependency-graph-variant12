# Этап 5. Сравнение графов с Maven

Эталонные деревья получены Apache Maven 3.9.12 и Maven Dependency
Plugin 3.9.0. В каждом эталонном проекте анализируемый пакет
подключён как зависимость. Узел проекта исключён из сравнения.
Сравниваются множества узлов и направленных рёбер.

## junit:junit:4.13.2

Совпали все узлы (2) и рёбра (1).

```mermaid
flowchart LR
    n0["junit:junit:4.13.2"]
    n1["org.hamcrest:hamcrest-core:1.3"]
    n0 --> n1
```

```text
junit:junit:4.13.2
`-- org.hamcrest:hamcrest-core:1.3
```

## org.apache.commons:commons-text:1.12.0

Совпали все узлы (2) и рёбра (1).

```mermaid
flowchart LR
    n0["org.apache.commons:commons-text:1.12.0"]
    n1["org.apache.commons:commons-lang3:3.14.0"]
    n0 --> n1
```

```text
org.apache.commons:commons-text:1.12.0
`-- org.apache.commons:commons-lang3:3.14.0
```

## org.apache.httpcomponents:httpclient:4.5.14

Совпали все узлы (4) и рёбра (3).

```mermaid
flowchart LR
    n0["org.apache.httpcomponents:httpclient:4.5.14"]
    n1["org.apache.httpcomponents:httpcore:4.4.16"]
    n2["commons-logging:commons-logging:1.2"]
    n3["commons-codec:commons-codec:1.11"]
    n0 --> n1
    n0 --> n2
    n0 --> n3
```

```text
org.apache.httpcomponents:httpclient:4.5.14
|-- org.apache.httpcomponents:httpcore:4.4.16
|-- commons-logging:commons-logging:1.2
`-- commons-codec:commons-codec:1.11
```
