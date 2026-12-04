"""Задание: алгоритм Флойда — Уоршелла.

Все кратчайшие пути сразу между всеми парами вершин. Работает с
отрицательными рёбрами и находит циклы отрицательного веса.
"""

from __future__ import annotations

import heapq
import random

INF = float("inf")


class NegativeCycleError(ValueError):
    """В графе есть цикл отрицательного веса."""


def floyd_warshall(vertices, edges: list[tuple]) -> dict:
    """Кратчайшие расстояния между всеми парами вершин.

    vertices — вершины графа;
    edges    — рёбра (u, v, w), вес может быть отрицательным.

    Возвращает словарь словарей: dist[u][v] — кратчайшее расстояние,
    INF — если пути нет. Если в графе есть отрицательный цикл —
    NegativeCycleError.
    """
    nodes = list(dict.fromkeys(vertices))
    known = set(nodes)
    for u, v, _ in edges:                 # вершины, встречающиеся только в рёбрах
        if u not in known:
            nodes.append(u)
            known.add(u)
        if v not in known:
            nodes.append(v)
            known.add(v)

    n = len(nodes)
    index = {node: i for i, node in enumerate(nodes)}

    # Матрица расстояний: напрямую известные рёбра и нули на диагонали.
    dist = [[INF] * n for _ in range(n)]
    for i in range(n):
        dist[i][i] = 0
    for u, v, weight in edges:
        i, j = index[u], index[v]
        if weight < dist[i][j]:           # из параллельных рёбер берём лёгкое
            dist[i][j] = weight

    # Основной тройной цикл: k — вершина, через которую разрешаем проходить.
    for k in range(n):
        row_k = dist[k]
        for i in range(n):
            row_i = dist[i]
            through_k = row_i[k]
            if through_k == INF:
                continue
            for j in range(n):
                candidate = through_k + row_k[j]
                if candidate < row_i[j]:
                    row_i[j] = candidate

    for i in range(n):
        if dist[i][i] < 0:
            raise NegativeCycleError(f"отрицательный цикл через вершину {nodes[i]!r}")

    return {
        u: {v: dist[i][j] for j, v in enumerate(nodes)}
        for i, u in enumerate(nodes)
    }


# --------------------------------------------------------------------------
# Эталоны для проверки
# --------------------------------------------------------------------------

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


def _bellman_ford(n: int, edges: list[tuple], source: int) -> list[float]:
    dist = [INF] * n
    dist[source] = 0
    for _ in range(n - 1):
        changed = False
        for u, v, w in edges:
            if dist[u] + w < dist[v]:
                dist[v] = dist[u] + w
                changed = True
        if not changed:
            break
    return dist


# --------------------------------------------------------------------------
# Самопроверка и демонстрация
# --------------------------------------------------------------------------

def _self_test() -> None:
    rng = random.Random(42)

    # --- отрицательное ребро без цикла ---
    edges = [(0, 1, 4), (0, 2, 5), (1, 2, -3), (2, 3, 2), (3, 1, 1)]
    dist = floyd_warshall([0, 1, 2, 3], edges)
    assert dist[0][3] == 3 and dist[0][2] == 1
    assert dist[1][2] == -3 and dist[3][1] == 1
    assert dist[2][0] == INF and dist[3][0] == INF

    # --- диагональ, пустой граф, одна вершина ---
    assert dist[0][0] == 0 and dist[3][3] == 0
    assert floyd_warshall([], []) == {}
    assert floyd_warshall([7], []) == {7: {7: 0}}

    # --- параллельные рёбра: остаётся минимальное ---
    assert floyd_warshall([0, 1], [(0, 1, 5), (0, 1, 2)])[0][1] == 2

    # --- отрицательный цикл (даже недостижимый из какой-то вершины) ---
    for cycle in ([(0, 1, 1), (1, 2, -3), (2, 0, 1)],
                  [(2, 3, -10), (3, 2, 1)]):
        try:
            floyd_warshall([0, 1, 2, 3], cycle)
        except NegativeCycleError:
            pass
        else:
            raise AssertionError(f"должен найтись отрицательный цикл: {cycle}")

    # --- случайные графы без отрицательных весов: сверка с Дейкстрой ---
    for _ in range(200):
        n = rng.randint(1, 9)
        edges = [(rng.randrange(n), rng.randrange(n), rng.randint(1, 20))
                 for _ in range(n * 2)]
        dist = floyd_warshall(range(n), edges)
        for source in range(n):
            expected = _dijkstra(n, edges, source)
            assert [dist[source][v] for v in range(n)] == expected

    # --- случайные DAG с отрицательными рёбрами: сверка с Беллманом — Фордом ---
    for _ in range(200):
        n = rng.randint(2, 9)
        edges = [(u, v, rng.randint(-10, 10))
                 for u in range(n) for v in range(u + 1, n)
                 if rng.random() < 0.35]
        dist = floyd_warshall(range(n), edges)
        for source in range(n):
            expected = _bellman_ford(n, edges, source)
            assert [dist[source][v] for v in range(n)] == expected

    # --- матрица 150x150: тройной цикл отрабатывает за разумное время ---
    n = 150
    edges = [(i, (i + 1) % n, 1) for i in range(n)]
    dist = floyd_warshall(range(n), edges)
    assert dist[0][n - 1] == n - 1

    print("self-tests: ok")


def _print_table(dist: dict) -> None:
    nodes = list(dist)
    print("      " + "".join(f"{str(node):>6}" for node in nodes))
    for u in nodes:
        cells = "".join(
            f"{'∞' if dist[u][v] == INF else dist[u][v]:>6}" for v in nodes
        )
        print(f"{str(u):>4}  {cells}")


def _demo() -> None:
    edges = [(0, 1, 4), (0, 2, 5), (1, 2, -3), (2, 3, 2), (3, 1, 1)]
    print("\n--- Граф (есть ребро веса -3) ---")
    for u, v, w in edges:
        print(f"  {u} -> {v}  ({w})")

    print("\n--- Матрица кратчайших расстояний ---")
    _print_table(floyd_warshall([0, 1, 2, 3], edges))

    print("\n--- Отрицательный цикл ---")
    try:
        floyd_warshall([0, 1, 2], [(0, 1, 1), (1, 2, -3), (2, 0, 1)])
    except NegativeCycleError as error:
        print("  ошибка:", error)


if __name__ == "__main__":
    _self_test()
    _demo()
