"""Задание: алгоритм Прима — минимальное остовное дерево.

Пример реализации на двоичной куче (heapq). Граф задаётся словарём смежности:
{вершина: [(сосед, вес), ...]}. Алгоритм растёт из одной вершины, каждый раз
добавляя самое дешёвое ребро, ведущее к ещё не посещённой вершине.
"""

from __future__ import annotations

import heapq
import random


def prim(graph: dict, start=None) -> tuple[list[tuple], int]:
    """Минимальное остовное дерево алгоритмом Прима.

    Возвращает (рёбра, суммарный вес), где ребро — это (u, v, w).
    Если граф несвязный, остовного дерева нет — возбуждает ValueError.
    """
    if not graph:
        return [], 0

    if start is None:
        start = next(iter(graph))

    visited = {start}
    # куча хранит рёбра-кандидаты: (вес, откуда, куда)
    heap = [(weight, start, to) for to, weight in graph[start]]
    heapq.heapify(heap)

    edges: list[tuple] = []
    total = 0

    while heap and len(visited) < len(graph):
        weight, u, v = heapq.heappop(heap)
        if v in visited:
            continue                    # ребро ведёт внутрь дерева — пропускаем
        visited.add(v)
        edges.append((u, v, weight))
        total += weight
        for to, w in graph[v]:
            if to not in visited:
                heapq.heappush(heap, (w, v, to))

    if len(visited) != len(graph):
        raise ValueError("граф несвязный: остовного дерева не существует")
    return edges, total


# --------------------------------------------------------------------------
# Эталон для проверки: Крускал
# --------------------------------------------------------------------------

def _kruskal_weight(graph: dict) -> int:
    parent = {node: node for node in graph}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    total = 0
    merged = 0
    for u, v, w in sorted(
        {(min(a, b), max(a, b), weight)
         for a, neighbours in graph.items()
         for b, weight in neighbours},
        key=lambda edge: edge[2],
    ):
        ru, rv = find(u), find(v)
        if ru != rv:
            parent[ru] = rv
            total += w
            merged += 1
    if merged != len(graph) - 1:
        raise ValueError("граф несвязный")
    return total


# --------------------------------------------------------------------------
# Самопроверка и демонстрация
# --------------------------------------------------------------------------

def _random_connected_graph(rng: random.Random, n: int):
    graph = {i: [] for i in range(n)}
    edges = set()

    def add(u, v, w):
        if u == v or (min(u, v), max(u, v)) in edges:
            return
        edges.add((min(u, v), max(u, v)))
        graph[u].append((v, w))
        graph[v].append((u, w))

    for v in range(1, n):                       # случайное дерево — связность
        add(rng.randrange(v), v, rng.randint(1, 20))
    for _ in range(n):                          # ещё немного рёбер
        add(rng.randrange(n), rng.randrange(n), rng.randint(1, 20))
    return graph


def _self_test() -> None:
    rng = random.Random(42)

    # --- классический пример ---
    graph = {
        0: [(1, 2), (3, 6)],
        1: [(0, 2), (2, 3), (3, 8), (4, 5)],
        2: [(1, 3), (4, 7)],
        3: [(0, 6), (1, 8), (4, 9)],
        4: [(1, 5), (2, 7), (3, 9)],
    }
    edges, total = prim(graph)
    assert total == 16
    assert len(edges) == 4
    assert sum(w for _, _, w in edges) == total

    # --- пустой граф и одна вершина ---
    assert prim({}) == ([], 0)
    assert prim({0: []}) == ([], 0)

    # --- строки как вершины ---
    roads = {
        "A": [("B", 1), ("C", 4)],
        "B": [("A", 1), ("C", 2)],
        "C": [("A", 4), ("B", 2)],
    }
    assert prim(roads, "A")[1] == 3

    # --- несвязный граф ---
    try:
        prim({0: [(1, 1)], 1: [(0, 1)], 2: []})
    except ValueError:
        pass
    else:
        raise AssertionError("несвязный граф должен отвергаться")

    # --- сверка с Крускалом на 300 случайных графах ---
    for _ in range(300):
        n = rng.randint(1, 12)
        random_graph = _random_connected_graph(rng, n)
        mst, weight = prim(random_graph)
        assert weight == _kruskal_weight(random_graph)
        assert len(mst) == n - 1
        if n > 1:
            touched = {u for u, _, _ in mst} | {v for _, v, _ in mst}
            assert touched == set(random_graph)

    # --- большая цепочка: 20 000 вершин ---
    n = 20_000
    chain = {i: [] for i in range(n)}
    for i in range(n - 1):
        chain[i].append((i + 1, 1))
        chain[i + 1].append((i, 1))
    _, weight = prim(chain)
    assert weight == n - 1

    print("self-tests: ok")


def _demo() -> None:
    graph = {
        0: [(1, 2), (3, 6)],
        1: [(0, 2), (2, 3), (3, 8), (4, 5)],
        2: [(1, 3), (4, 7)],
        3: [(0, 6), (1, 8), (4, 9)],
        4: [(1, 5), (2, 7), (3, 9)],
    }
    print("\n--- Граф ---")
    shown = set()
    for u, neighbours in graph.items():
        for v, w in neighbours:
            if (min(u, v), max(u, v)) not in shown:
                shown.add((min(u, v), max(u, v)))
                print(f"  {u} --{w}-- {v}")

    edges, total = prim(graph)
    print("\n--- Минимальное остовное дерево ---")
    for u, v, w in edges:
        print(f"  {u} --{w}-- {v}")
    print("суммарный вес:", total)


if __name__ == "__main__":
    _self_test()
    _demo()
