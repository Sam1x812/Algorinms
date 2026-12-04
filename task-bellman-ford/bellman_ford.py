"""Задание: алгоритм Беллмана — Форда.

Кратчайшие пути от одной вершины в графе с рёбрами произвольного веса,
в том числе отрицательного. Заодно алгоритм находит отрицательные циклы.
"""

from __future__ import annotations

import heapq
import random

INF = float("inf")


class NegativeCycleError(ValueError):
    """Достижимый из источника цикл отрицательного веса."""


def bellman_ford(vertices, edges: list[tuple], source):
    """Кратчайшие расстояния от source.

    vertices — вершины графа;
    edges    — рёбра (u, v, w), вес может быть отрицательным;
    source   — стартовая вершина.

    Возвращает (dist, prev): словари расстояние и предшественник.
    Если из source достижим цикл отрицательного веса — NegativeCycleError.
    Недостижимые вершины остаются с расстоянием inf.
    """
    nodes = set(vertices)
    for u, v, _ in edges:
        nodes.add(u)
        nodes.add(v)
    if source not in nodes:
        raise ValueError(f"вершины {source!r} нет в графе")

    dist = {node: INF for node in nodes}
    prev = {node: None for node in nodes}
    dist[source] = 0

    # После i полных проходов известны все пути не длиннее i рёбер.
    for _ in range(len(nodes) - 1):
        changed = False
        for u, v, weight in edges:
            if dist[u] + weight < dist[v]:
                dist[v] = dist[u] + weight
                prev[v] = u
                changed = True
        if not changed:
            break

    # Если после V-1 проходов что-то ещё улучшается — есть отрицательный цикл.
    for u, v, weight in edges:
        if dist[u] + weight < dist[v]:
            raise NegativeCycleError(
                f"цикл отрицательного веса достижим из {source!r}"
            )
    return dist, prev


def restore_path(prev: dict, source, target) -> list | None:
    """Восстанавливает путь source -> target по словарю предшественников."""
    path: list = []
    node = target
    while node is not None:
        path.append(node)
        if node == source:
            return path[::-1]
        node = prev[node]
    return None


# --------------------------------------------------------------------------
# Эталоны для проверки
# --------------------------------------------------------------------------

def _floyd_warshall(n: int, edges: list[tuple]) -> list[list[float]]:
    dist = [[INF] * n for _ in range(n)]
    for i in range(n):
        dist[i][i] = 0
    for u, v, w in edges:
        dist[u][v] = min(dist[u][v], w)
    for k in range(n):
        for i in range(n):
            for j in range(n):
                through = dist[i][k] + dist[k][j]
                if through < dist[i][j]:
                    dist[i][j] = through
    return dist


def _dijkstra(n: int, edges: list[tuple], source: int) -> list[float]:
    graph = [[] for _ in range(n)]
    for u, v, w in edges:
        graph[u].append((v, w))
    dist = [INF] * n
    dist[source] = 0
    heap = [(0, source)]
    while heap:
        d, u = heapq.heappop(heap)
        if d != dist[u]:
            continue
        for v, w in graph[u]:
            if d + w < dist[v]:
                dist[v] = d + w
                heapq.heappush(heap, (dist[v], v))
    return dist


# --------------------------------------------------------------------------
# Самопроверка и демонстрация
# --------------------------------------------------------------------------

def _self_test() -> None:
    rng = random.Random(42)

    # --- отрицательное ребро без отрицательного цикла ---
    vertices = [0, 1, 2, 3]
    edges = [(0, 1, 4), (0, 2, 5), (1, 2, -3), (2, 3, 2), (3, 1, 1)]
    dist, prev = bellman_ford(vertices, edges, 0)
    assert dist == {0: 0, 1: 4, 2: 1, 3: 3}, dist
    assert restore_path(prev, 0, 3) == [0, 1, 2, 3]
    assert restore_path(prev, 0, 0) == [0]

    # --- недостижимая вершина ---
    dist, _ = bellman_ford([0, 1], [(0, 1, 1), (2, 3, 1)], 0)
    assert dist[2] == INF and dist[3] == INF

    # --- отрицательный цикл, достижимый из источника ---
    try:
        bellman_ford([0, 1, 2], [(0, 1, 1), (1, 2, -3), (2, 0, 1)], 0)
    except NegativeCycleError:
        pass
    else:
        raise AssertionError("должен найтись отрицательный цикл")

    # --- отрицательный цикл, недостижимый из источника, не мешает ---
    dist, _ = bellman_ford([0, 1, 2, 3], [(0, 1, 5), (2, 3, -10), (3, 2, 1)], 0)
    assert dist[0] == 0 and dist[1] == 5

    # --- пустой граф и ошибки входа ---
    assert bellman_ford([0], [], 0) == ({0: 0}, {0: None})
    try:
        bellman_ford([0], [], 5)
    except ValueError:
        pass
    else:
        raise AssertionError("неизвестный источник должен отвергаться")

    # --- случайные DAG (рёбра только вперёд, циклов нет): сверка с Флойдом ---
    for _ in range(200):
        n = rng.randint(2, 9)
        edges = [(u, v, rng.randint(-10, 10))
                 for u in range(n) for v in range(u + 1, n)
                 if rng.random() < 0.35]
        dist, _ = bellman_ford(range(n), edges, 0)
        expected = _floyd_warshall(n, edges)[0]
        assert [dist[i] for i in range(n)] == expected

    # --- случайные графы без отрицательных весов: сверка с Дейкстрой ---
    for _ in range(200):
        n = rng.randint(1, 10)
        edges = [(rng.randrange(n), rng.randrange(n), rng.randint(1, 20))
                 for _ in range(n * 2)]
        dist, _ = bellman_ford(range(n), edges, 0)
        assert [dist[i] for i in range(n)] == _dijkstra(n, edges, 0)

    # --- длинная цепочка: ранний выход, когда улучшений больше нет ---
    n = 2_000
    chain = [(i, i + 1, 1) for i in range(n - 1)]
    dist, _ = bellman_ford(range(n), chain, 0)
    assert dist[n - 1] == n - 1

    print("self-tests: ok")


def _demo() -> None:
    print("\n--- Граф с отрицательным ребром ---")
    vertices = [0, 1, 2, 3]
    edges = [(0, 1, 4), (0, 2, 5), (1, 2, -3), (2, 3, 2), (3, 1, 1)]
    for u, v, w in edges:
        print(f"  {u} -> {v}  ({w})")

    dist, prev = bellman_ford(vertices, edges, 0)
    print("\n  кратчайшие расстояния от 0:")
    for node in sorted(dist):
        print(f"    до {node}: {dist[node]}")

    print("  путь 0 -> 3:", restore_path(prev, 0, 3))

    print("\n--- Отрицательный цикл ---")
    cycle = [(0, 1, 1), (1, 2, -3), (2, 0, 1)]
    try:
        bellman_ford([0, 1, 2], cycle, 0)
    except NegativeCycleError as error:
        print("  ошибка:", error)


if __name__ == "__main__":
    _self_test()
    _demo()
