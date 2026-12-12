from dataclasses import dataclass, field


@dataclass
class Package:
    name: str
    dependencies: list[str]
    source_hash: str
    config_hash: str
    prior: dict[str, str] = field(default_factory=dict)


def topological_order(packages: dict[str, Package]) -> list[str]:
    """Return a stable order. Unknown dependencies are baseline-ignored."""
    indegree = {name: 0 for name in packages}
    children = {name: [] for name in packages}
    for package in packages.values():
        for dependency in package.dependencies:
            if dependency in packages:
                indegree[package.name] += 1
                children[dependency].append(package.name)
    ready = sorted(name for name, count in indegree.items() if count == 0)
    order = []
    while ready:
        name = ready.pop(0)
        order.append(name)
        for child in sorted(children[name]):
            indegree[child] -= 1
            if indegree[child] == 0:
                ready.append(child)
                ready.sort()
    if len(order) != len(packages):
        raise ValueError("cycle detected in build graph")
    return order
