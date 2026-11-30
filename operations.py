"""Order packages so that each dependency appears before its dependents."""

from collections import deque

from graph import Graph


def dependency_order(graph: Graph) -> list[str]:
    dependents: dict[str, list[str]] = {node: [] for node in graph}
    remaining = {node: len(children) for node, children in graph.items()}
    for node, children in graph.items():
        for child in children:
            dependents[child].append(node)

    ready = deque(node for node, count in remaining.items() if count == 0)
    order = []
    while ready:
        node = ready.popleft()
        order.append(node)
        for dependent in dependents[node]:
            remaining[dependent] -= 1
            if remaining[dependent] == 0:
                ready.append(dependent)
    if len(order) != len(graph):
        blocked = ', '.join(node for node, count in remaining.items() if count)
        raise ValueError(f'из-за цикла порядок невозможен; не упорядочены: {blocked}')
    return order
