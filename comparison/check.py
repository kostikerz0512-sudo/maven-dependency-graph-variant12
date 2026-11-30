"""Compare CLI graphs with saved Maven Dependency Plugin JSON trees."""

import json
from pathlib import Path

from config import Config
from graph import build_graph
from render import ascii_tree, mermaid

ROOT = Path(__file__).resolve().parents[1]
SAMPLES = ('junit', 'commons-text', 'httpclient')


def label(node):
    value = ':'.join(node[field] for field in ('groupId', 'artifactId', 'version'))
    kind = node['type']
    classifier = node.get('classifier', '')
    if kind != 'jar' or classifier:
        value += f' [{kind}{":" + classifier if classifier else ""}]'
    return value


def read_reference(path):
    wrapper = json.loads(path.read_text())
    root, = wrapper['children']
    nodes = set()
    edges = set()
    stack = [root]
    while stack:
        parent = stack.pop()
        name = label(parent)
        nodes.add(name)
        children = parent.get('children', [])
        edges.update((name, label(child)) for child in children)
        stack.extend(children)
    return nodes, edges


def main():
    print('# Этап 5. Сравнение графов с Maven')
    print()
    print('Эталонные деревья получены Apache Maven 3.9.12 и Maven Dependency')
    print('Plugin 3.9.0. В каждом эталонном проекте анализируемый пакет')
    print('подключён как зависимость. Узел проекта исключён из сравнения.')
    print('Сравниваются множества узлов и направленных рёбер.')
    for sample in SAMPLES:
        graph = build_graph(Config.read(ROOT / 'examples' / f'{sample}.toml'))
        actual_nodes = set(graph)
        actual_edges = {(parent, child) for parent, children in graph.items()
                        for child in children}
        expected_nodes, expected_edges = read_reference(
            ROOT / 'comparison' / sample / 'maven-tree.json'
        )
        if (actual_nodes, actual_edges) != (expected_nodes, expected_edges):
            raise SystemExit(
                f'{sample}: расхождение с Maven. '
                f'Узлы: {actual_nodes ^ expected_nodes}. '
                f'Рёбра: {actual_edges ^ expected_edges}.'
            )
        print()
        print(f'## {next(iter(graph))}')
        print()
        print(f'Совпали все узлы ({len(actual_nodes)}) и рёбра ({len(actual_edges)}).')
        print()
        print('```mermaid')
        print(mermaid(graph))
        print('```')
        print()
        print('```text')
        print(ascii_tree(graph))
        print('```')


if __name__ == '__main__':
    main()
