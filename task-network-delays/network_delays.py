"""Задание: задержки в сети.

Задержка маршрутизатора — расстояние до ближайшей точки входа (шлюза).
Нужна сумма задержек по всем маршрутизаторам.

Это задача о кратчайших путях из нескольких источников (multi-source shortest
paths) в неориентированном графе с целыми положительными весами. Так как все
расстояния целые и не превосходят суммарной длины проводов (<= 100*r),
используется алгоритм Диала: Дейкстра, где очередь с приоритетом заменена
массивом «ведёр» по расстоянию. Это даёт O(r + E + D) = O(r).
"""

from __future__ import annotations

import heapq
import random


def distances(routers: int, wires: list[tuple[int, int, int]],
              entry_points: list[int]) -> list[int]:
    """Кратчайшее расстояние от каждого маршрутизатора до ближайшей точки входа.

    routers      — число маршрутизаторов (вершины 0..routers-1);
    wires        — провода (u, v, w): неориентированное ребро длины w;
    entry_points — вершины, подключённые к Интернету (их задержка 0).

    Если какой-то маршрутизатор недостижим, возбуждает ValueError: по условию
    задержка каждого маршрутизатора конечна.
    """
    if routers < 0:
        raise ValueError("число маршрутизаторов не может быть отрицательным")
    if routers == 0:
        return []
    if not entry_points:
        raise ValueError("нет точек входа — задержка не определена")

    graph: list[list[tuple[int, int]]] = [[] for _ in range(routers)]
    total_length = 0
    for u, v, w in wires:
        if w <= 0:
            raise ValueError("длина провода должна быть положительной")
        graph[u].append((v, w))
        graph[v].append((u, w))
        total_length += w

    infinity = total_length + 1          # любой кратчайший путь не длиннее total_length
    dist = [infinity] * routers

    # Ведро d хранит вершины, до которых нашли путь длины d.
    buckets: list[list[int]] = [[] for _ in range(total_length + 1)]
    for source in entry_points:
        dist[source] = 0
        buckets[0].append(source)

    for current_distance, bucket in enumerate(buckets):
        for u in bucket:
            if dist[u] != current_distance:
                continue                 # устаревшая запись, вершину уже улучшили
            for v, w in graph[u]:
                candidate = current_distance + w
                if candidate < dist[v]:
                    dist[v] = candidate
                    buckets[candidate].append(v)

    unreachable = [node for node, value in enumerate(dist) if value == infinity]
    if unreachable:
        shown = ", ".join(map(str, unreachable[:10]))
        raise ValueError(f"нет пути к точке входа у маршрутизаторов: {shown}")
    return dist


def total_delay(routers: int, wires: list[tuple[int, int, int]],
                entry_points: list[int]) -> int:
    """Суммарная задержка по всем маршрутизаторам."""
    return sum(distances(routers, wires, entry_points))


# --------------------------------------------------------------------------
# Эталонные реализации для проверки
# --------------------------------------------------------------------------

def _reference_distances(routers, wires, entry_points):
    """Обычная Дейкстра с двоичной кучей — для сверки (O(r log r))."""
    graph = [[] for _ in range(routers)]
    for u, v, w in wires:
        graph[u].append((v, w))
        graph[v].append((u, w))
    dist = [float("inf")] * routers
    heap = [(0, source) for source in entry_points]
    heapq.heapify(heap)
    for source in entry_points:
        dist[source] = 0
    while heap:
        d, u = heapq.heappop(heap)
        if d != dist[u]:
            continue
        for v, w in graph[u]:
            if d + w < dist[v]:
                dist[v] = d + w
                heapq.heappush(heap, (dist[v], v))
    return dist


def _expanded_bfs_distances(routers, wires, entry_points):
    """Разбиваем провода на единичные отрезки и пускаем BFS из всех входов.

    Так доказывается, что задача сводится к BFS на графе размера O(r):
    суммарная длина проводов <= 100*r, значит единичных рёбер тоже O(r).
    """
    graph = [[] for _ in range(routers)]
    next_node = routers
    for u, v, w in wires:
        previous = u
        for _ in range(w - 1):
            graph.append([])
            node = next_node
            next_node += 1
            graph[previous].append(node)
            graph[node].append(previous)
            previous = node
        graph[previous].append(v)
        graph[v].append(previous)

    dist = [-1] * len(graph)
    queue = list(entry_points)
    for source in entry_points:
        dist[source] = 0
    for u in queue:                       # список растёт — это BFS без deque
        for v in graph[u]:
            if dist[v] == -1:
                dist[v] = dist[u] + 1
                queue.append(v)
    return dist[:routers]


# --------------------------------------------------------------------------
# Самопроверка и демонстрация
# --------------------------------------------------------------------------

def _random_network(rng: random.Random, n: int, max_weight: int = 5):
    wires = []
    for v in range(1, n):                 # случайное дерево — сеть связна
        wires.append((rng.randrange(v), v, rng.randint(1, max_weight)))
    for _ in range(n // 4):               # немного дополнительных проводов
        u, v = rng.sample(range(n), 2)
        wires.append((u, v, rng.randint(1, max_weight)))
    sources = rng.sample(range(n), rng.randint(1, min(3, n)))
    return wires, sources


def _self_test() -> None:
    rng = random.Random(42)

    # --- простые случаи ---
    assert distances(0, [], []) == []
    assert total_delay(1, [], [0]) == 0
    assert distances(2, [(0, 1, 7)], [1]) == [7, 0]
    assert distances(3, [(0, 1, 1), (1, 2, 1)], [0]) == [0, 1, 2]
    assert distances(3, [(0, 1, 1), (1, 2, 1)], [1]) == [1, 0, 1]
    assert distances(3, [(0, 1, 1), (1, 2, 1)], [0, 2]) == [0, 1, 0]

    # --- несколько точек входа: побеждает ближайшая ---
    wires = [(0, 1, 9), (1, 2, 1), (0, 2, 9)]
    assert distances(3, wires, [0, 2]) == [0, 1, 0]

    # --- недостижимая вершина ---
    try:
        distances(2, [], [0])
    except ValueError:
        pass
    else:
        raise AssertionError("должна быть ошибка про недостижимую вершину")

    try:
        distances(2, [(0, 1, 0)], [0])
    except ValueError:
        pass
    else:
        raise AssertionError("нулевой вес должен отвергаться")

    # --- сверка с Дейкстрой и с BFS на «раздутом» графе ---
    for _ in range(300):
        n = rng.randint(1, 30)
        wires, sources = _random_network(rng, n)
        fast = distances(n, wires, sources)
        assert fast == _reference_distances(n, wires, sources)
        assert fast == _expanded_bfs_distances(n, wires, sources)

    # --- суммарная длина <= 100*r (как в условии) ---
    for _ in range(50):
        n = rng.randint(1, 40)
        wires, sources = _random_network(rng, n)
        assert sum(w for _, _, w in wires) <= 100 * n
        assert sum(distances(n, wires, sources)) == total_delay(n, wires, sources)

    # --- длинная цепочка: O(r), рекурсии нет, расстояния большие ---
    n = 50_000
    chain = [(i, i + 1, 1) for i in range(n - 1)]
    result = distances(n, chain, [0])
    assert result[0] == 0 and result[-1] == n - 1
    assert total_delay(n, chain, [0]) == n * (n - 1) // 2

    print("self-tests: ok")


def _demo() -> None:
    routers = 8
    wires = [
        (0, 1, 4),
        (1, 2, 2),
        (2, 3, 7),
        (0, 4, 1),
        (4, 5, 3),
        (5, 3, 2),
        (1, 5, 8),
        (6, 7, 5),
    ]
    entry_points = [0, 7]

    print("\n--- Сеть ---")
    print("  маршрутизаторы:", routers, "| точки входа:", entry_points)
    for u, v, w in wires:
        print(f"  {u} --{w}-- {v}")

    delay = distances(routers, wires, entry_points)
    print("\n  задержка каждого маршрутизатора:")
    for node, value in enumerate(delay):
        print(f"    роутер {node}: {value} м")

    print("\n  суммарная задержка:", sum(delay), "м")


if __name__ == "__main__":
    _self_test()
    _demo()
