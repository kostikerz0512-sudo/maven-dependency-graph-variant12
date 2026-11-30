"""Serialize the reachable graph as Mermaid or an ASCII spanning tree."""

from graph import Graph


def mermaid(graph: Graph) -> str:
    ids = {package: f'n{index}' for index, package in enumerate(graph)}
    lines = ['flowchart LR']
    for package, node in ids.items():
        label = package.replace('#', '#35;').replace('"', '#quot;')
        lines.append(f'    {node}["{label}"]')
    for package, children in graph.items():
        for child in children:
            lines.append(f'    {ids[package]} --> {ids[child]}')
    return '\n'.join(lines)


def ascii_tree(graph: Graph) -> str:
    root = next(iter(graph))
    lines = [root]
    route = {root}
    expanded = {root}
    stack = [(root, '', iter(enumerate(graph[root], start=1)))]
    while stack:
        package, prefix, children = stack[-1]
        next_child = next(children, None)
        if next_child is None:
            route.remove(package)
            stack.pop()
            continue
        position, child = next_child
        last = position == len(graph[package])
        branch = '`-- ' if last else '|-- '
        if child in route:
            lines.append(f'{prefix}{branch}{child} [cycle]')
        elif child in expanded:
            lines.append(f'{prefix}{branch}{child} [shared]')
        else:
            lines.append(f'{prefix}{branch}{child}')
            route.add(child)
            expanded.add(child)
            indent = '    ' if last else '|   '
            stack.append((child, prefix + indent, iter(enumerate(graph[child], start=1))))
    return '\n'.join(lines)
