"""Build the reachable graph in breadth-first order."""

import tomllib
from collections import deque
from pathlib import Path

from config import TEST_NAME, Config
from maven import MavenRepository, checked_artifact

Graph = dict[str, dict[str, None]]
Exclusions = frozenset[tuple[str, str]]


def local_graph(path: Path, root: str) -> Graph:
    with path.open('rb') as file:
        entries = tomllib.load(file)
    for package, children in entries.items():
        if not TEST_NAME.fullmatch(package) or not isinstance(children, list):
            raise ValueError(f'{package}: ожидается запись вида A = ["B", "C"]')
        for child in children:
            if not isinstance(child, str) or child not in entries:
                raise ValueError(f'{package}: зависимость {child!r} не объявлена')
    if root not in entries:
        raise ValueError(f'пакет {root} отсутствует в тестовом репозитории')
    graph: Graph = {root: {}}
    queue = deque([root])
    while queue:
        package = queue.popleft()
        for child in entries[package]:
            graph[package][child] = None
            if child not in graph:
                graph[child] = {}
                queue.append(child)
    return graph


def is_excluded(group: str, name: str, exclusions: Exclusions) -> bool:
    return any(left in ('*', group) and right in ('*', name)
               for left, right in exclusions)


def maven_graph(config: Config) -> Graph:
    repo = MavenRepository(config.repository)
    root = checked_artifact(*config.package.split(':'), config.version)
    root_label = ':'.join(root)
    root_management = repo.model(root).managed
    selected = {(*root[:2], 'jar', ''): root}
    graph: Graph = {root_label: {}}
    initial = (root, root_label, frozenset(), True)
    queue = deque([initial])
    seen = {initial}
    while queue:
        artifact, label, exclusions, is_root = queue.popleft()
        for dep in repo.direct(artifact):
            if dep.optional or is_excluded(dep.group, dep.name, exclusions):
                continue
            managed = None if is_root else root_management.get(dep.identity)
            scope = ((managed.scope if managed else '') or dep.scope or 'compile')
            if scope not in {'compile', 'runtime'}:
                continue
            version = (managed.version if managed else '') or dep.version
            if dep.identity not in selected:
                selected[dep.identity] = checked_artifact(dep.group, dep.name, version)
            chosen = selected[dep.identity]
            child_label = ':'.join(chosen)
            if dep.kind != 'jar' or dep.classifier:
                child_label += f' [{dep.kind}{":" + dep.classifier if dep.classifier else ""}]'
            graph[label][child_label] = None
            graph.setdefault(child_label, {})
            if child_label == root_label:
                continue
            child_exclusions = exclusions | dep.exclusions
            if managed:
                child_exclusions |= managed.exclusions
            state = (chosen, child_label, child_exclusions, False)
            if state not in seen:
                seen.add(state)
                queue.append(state)
    return graph


def build_graph(config: Config) -> Graph:
    if config.test_mode:
        return local_graph(Path(config.repository), config.package)
    return maven_graph(config)
