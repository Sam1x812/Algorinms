"""Задание: алгоритм Краскала — минимальное остовное дерево.

Пример реализации. Все рёбра сортируются по весу, затем перебираются от
самого лёгкого к самому тяжёлому: ребро берётся, если соединяет две разные
компоненты связности. Компоненты хранятся в системе непересекающихся
множеств (DSU) с объединением по размеру и сжатием путей.
"""

from __future__ import annotations

import random


class DisjointSet:
    """Система непересекающихся множеств (union-find)."""

    def __init__(self, nodes) -> None:
        self.parent = {node: node for node in nodes}
        self.size = {node: 1 for node in nodes}

    def find(self, x):
        root = x
        while self.parent[root] != root:      # ищем корень компоненты
            root = self.parent[root]
        while self.parent[x] != root:         # сжимаем путь
            self.parent[x], x = root, self.parent[x]
        return root

    def union(self, a, b) -> bool:
        """Объединяет компоненты. False, если они уже совпадают."""
        root_a, root_b = self.find(a), self.find(b)
        if root_a == root_b:
            return False
        if self.size[root_a] < self.size[root_b]:
            root_a, root_b = root_b, root_a
        self.parent[root_b] = root_a
        self.size[root_a] += self.size[root_b]
        return True


def kruskal(edges: list[tuple], vertices=None) -> tuple[list[tuple], int]:
    """Минимальное остовное дерево алгоритмом Краскала.

    edges    — список рёбер (u, v, w);
    vertices — вершины графа (если не указаны, берутся из рёбер).

    Возвращает (рёбра остовного дерева, суммарный вес).
    Несвязный граф — ValueError.
    """
    if vertices is None:
        vertices = set()
        for u, v, _ in edges:
            vertices.add(u)
            vertices.add(v)
    else:
        vertices = set(vertices)
        for u, v, _ in edges:                 # изолированные вершины не теряем
            vertices.add(u)
            vertices.add(v)

    if not vertices:
        return [], 0

    dsu = DisjointSet(vertices)
    mst: list[tuple] = []
    total = 0

    for u, v, weight in sorted(edges, key=lambda edge: edge[2]):
        if dsu.union(u, v):
            mst.append((u, v, weight))
            total += weight
            if len(mst) == len(vertices) - 1:
                break                          # дерево уже построено

    if len(mst) != len(vertices) - 1:
        raise ValueError("граф несвязный: остовного дерева не существует")
    return mst, total


# --------------------------------------------------------------------------
# Эталон для проверки: Прим
# --------------------------------------------------------------------------

def _prim_weight(edges: list[tuple]) -> int:
    graph: dict = {}
    for u, v, w in edges:
        graph.setdefault(u, []).append((v, w))
        graph.setdefault(v, []).append((u, w))
    import heapq

    start = next(iter(graph))
    visited = {start}
    heap = [(w, start, v) for v, w in graph[start]]
    heapq.heapify(heap)
    total = 0
    while heap and len(visited) < len(graph):
        w, _, v = heapq.heappop(heap)
        if v in visited:
            continue
        visited.add(v)
        total += w
        for to, weight in graph[v]:
            if to not in visited:
                heapq.heappush(heap, (weight, v, to))
    if len(visited) != len(graph):
        raise ValueError("несвязный")
    return total


# --------------------------------------------------------------------------
# Самопроверка и демонстрация
# --------------------------------------------------------------------------

def _random_connected_edges(rng: random.Random, n: int) -> list[tuple]:
    edges: list[tuple] = []
    seen: set[tuple] = set()

    def add(u, v, w):
        key = (min(u, v), max(u, v))
        if u != v and key not in seen:
            seen.add(key)
            edges.append((u, v, w))

    for v in range(1, n):                      # случайное дерево — связность
        add(rng.randrange(v), v, rng.randint(1, 20))
    for _ in range(n):                         # ещё немного рёбер
        add(rng.randrange(n), rng.randrange(n), rng.randint(1, 20))
    return edges


def _self_test() -> None:
    rng = random.Random(42)

    # --- классический пример ---
    edges = [
        (0, 1, 2), (0, 3, 6), (1, 2, 3), (1, 3, 8),
        (1, 4, 5), (2, 4, 7), (3, 4, 9),
    ]
    mst, total = kruskal(edges)
    assert total == 16
    assert len(mst) == 4
    assert sum(w for _, _, w in mst) == total

    # --- пустой граф и одна вершина ---
    assert kruskal([]) == ([], 0)
    assert kruskal([], [0]) == ([], 0)

    # --- строки как вершины ---
    roads = [("A", "B", 1), ("B", "C", 2), ("A", "C", 4)]
    assert kruskal(roads)[1] == 3

    # --- несвязный граф ---
    try:
        kruskal([(0, 1, 1), (2, 3, 1)])
    except ValueError:
        pass
    else:
        raise AssertionError("несвязный граф должен отвергаться")

    try:
        kruskal([(0, 1, 1)], [0, 1, 2])
    except ValueError:
        pass
    else:
        raise AssertionError("изолированная вершина делает граф несвязным")

    # --- сверка с Примом на 300 случайных графах ---
    for _ in range(300):
        n = rng.randint(2, 12)
        random_edges = _random_connected_edges(rng, n)
        mst, weight = kruskal(random_edges)
        assert weight == _prim_weight(random_edges)
        assert len(mst) == n - 1
        touched = {u for u, _, _ in mst} | {v for _, v, _ in mst}
        assert touched == set(range(n))

    # --- цепочка из 20 000 вершин ---
    n = 20_000
    chain = [(i, i + 1, 1) for i in range(n - 1)]
    assert kruskal(chain)[1] == n - 1

    print("self-tests: ok")


def _demo() -> None:
    edges = [
        (0, 1, 2), (0, 3, 6), (1, 2, 3), (1, 3, 8),
        (1, 4, 5), (2, 4, 7), (3, 4, 9),
    ]
    print("\n--- Граф ---")
    for u, v, w in edges:
        print(f"  {u} --{w}-- {v}")

    mst, total = kruskal(edges)
    print("\n--- Минимальное остовное дерево ---")
    for u, v, w in mst:
        print(f"  {u} --{w}-- {v}")
    print("суммарный вес:", total)


if __name__ == "__main__":
    _self_test()
    _demo()
