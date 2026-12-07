"""Итоговая практическая работа 3: графовые алгоритмы.

Задача 1. Жадная раскраска графа.
Задача 2. Поиск максимальной клики.

Граф хранится как словарь смежности: вершина -> множество соседей.
Все рёбра неориентированные.
"""

from __future__ import annotations

from collections.abc import Iterable

Graph = dict[str, set[str]]


# --------------------------------------------------------------------------
# Построение и проверка графа
# --------------------------------------------------------------------------

def build_graph(
    edges: Iterable[tuple[str, str]],
    vertices: Iterable[str] = (),
) -> Graph:
    """Построить неориентированный граф по списку рёбер.

    vertices позволяет добавить изолированные вершины.
    Петли (u, u) игнорируются: они не влияют ни на раскраску, ни на клику.
    """
    graph: Graph = {vertex: set() for vertex in vertices}

    for u, v in edges:
        if u == v:
            continue
        graph.setdefault(u, set()).add(v)
        graph.setdefault(v, set()).add(u)

    return graph


def is_valid_coloring(graph: Graph, coloring: dict[str, int]) -> bool:
    """Проверить, что раскраска корректна: соседи имеют разные цвета."""
    if set(coloring) != set(graph):
        return False
    return all(
        coloring[u] != coloring[v]
        for u in graph
        for v in graph[u]
    )


def is_clique(graph: Graph, vertices: Iterable[str]) -> bool:
    """Проверить, что переданные вершины образуют клику."""
    clique = list(vertices)
    if len(set(clique)) != len(clique):
        return False
    if any(vertex not in graph for vertex in clique):
        return False
    return all(
        v in graph[u]
        for i, u in enumerate(clique)
        for v in clique[i + 1:]
    )


# --------------------------------------------------------------------------
# Задача 1. Жадная раскраска графа
# --------------------------------------------------------------------------

def greedy_coloring(graph: Graph, order: Iterable[str] | None = None) -> dict[str, int]:
    """Раскрасить граф жадно: каждой вершине — минимальный свободный цвет.

    Вершины обходятся в порядке order (по умолчанию — порядок ключей graph).
    Цвета нумеруются с 0.

    Гарантируется корректная раскраска, но не обязательно минимальная:
    результат зависит от порядка обхода.

    Сложность: O(V + E) в среднем (поиск цветов соседей — через множество).
    Память: O(V).
    """
    vertices = list(graph) if order is None else list(order)

    if len(vertices) != len(graph) or set(vertices) != set(graph):
        raise ValueError("order должен содержать каждую вершину ровно один раз")

    coloring: dict[str, int] = {}

    for vertex in vertices:
        used_colors = {
            coloring[neighbor]
            for neighbor in graph[vertex]
            if neighbor in coloring
        }

        color = 0
        while color in used_colors:
            color += 1

        coloring[vertex] = color

    return coloring


def count_colors(coloring: dict[str, int]) -> int:
    """Количество использованных цветов (0, если вершин нет)."""
    return max(coloring.values(), default=-1) + 1


# --------------------------------------------------------------------------
# Задача 2. Максимальная клика
# --------------------------------------------------------------------------

def _greedy_color_order(candidates: set[str], graph: Graph) -> tuple[list[str], list[int]]:
    """Жадно раскрасить подграф на candidates.

    Возвращает вершины в порядке цветовых классов и границы: bounds[i] —
    число цветов, использованных для первых i+1 вершин. Любая клика среди
    них содержит не больше bounds[i] вершин, потому что вершины одного
    цвета не смежны. Эта оценка используется для отсечения в maximum_clique.
    """
    remaining = set(candidates)
    order: list[str] = []
    bounds: list[int] = []
    color = 0

    while remaining:
        color += 1
        available = set(remaining)

        while available:
            vertex = next(iter(available))
            order.append(vertex)
            bounds.append(color)

            remaining.remove(vertex)
            available.remove(vertex)
            available.difference_update(graph[vertex])

    return order, bounds


def maximum_clique(graph: Graph) -> list[str]:
    """Найти максимальную клику (точный алгоритм с отсечением).

    Используется поиск с возвратом (branch and bound): на каждом шаге
    кандидаты — вершины, смежные со всеми вершинами текущей клики. Жадная
    раскраска кандидатов даёт верхнюю оценку размера клики и позволяет
    отбрасывать ветви, которые не могут улучшить текущий ответ.

    Задача NP-полная, поэтому в худшем случае время экспоненциальное,
    но на практике отсечение работает очень хорошо.

    Возвращает список вершин одной из максимальных клик.
    """
    best: list[str] = []

    def expand(candidates: set[str], clique: list[str]) -> None:
        nonlocal best

        order, bounds = _greedy_color_order(candidates, graph)

        for i in range(len(order) - 1, -1, -1):
            # Даже если взять все оставшиеся кандидаты, клика не станет
            # больше лучшей найденной — дальше искать бессмысленно.
            if len(clique) + bounds[i] <= len(best):
                return

            vertex = order[i]
            extended = clique + [vertex]

            if len(extended) > len(best):
                best = extended

            expand(candidates & graph[vertex], extended)
            candidates.remove(vertex)

    expand(set(graph), [])
    return best


# --------------------------------------------------------------------------
# Самотесты и демонстрация
# --------------------------------------------------------------------------

def _self_test() -> None:
    # Пустой граф и одиночная вершина
    empty: Graph = {}
    assert greedy_coloring(empty) == {}
    assert count_colors({}) == 0
    assert maximum_clique(empty) == []

    single = build_graph([], vertices=["A"])
    assert greedy_coloring(single) == {"A": 0}
    assert maximum_clique(single) == ["A"]

    # Путь A - B - C: 2 цвета, максимальная клика размера 2
    path = build_graph([("A", "B"), ("B", "C")])
    path_coloring = greedy_coloring(path)
    assert is_valid_coloring(path, path_coloring)
    assert count_colors(path_coloring) == 2
    assert len(maximum_clique(path)) == 2

    # Цикл C5: 2 цвета, максимальная клика размера 2
    cycle5 = build_graph([
        ("A", "B"), ("B", "C"), ("C", "D"), ("D", "E"), ("E", "A"),
    ])
    cycle_coloring = greedy_coloring(cycle5, order=["A", "B", "C", "D", "E"])
    assert is_valid_coloring(cycle5, cycle_coloring)
    assert count_colors(cycle_coloring) == 3  # жадный алгоритм не всегда оптимален
    assert len(maximum_clique(cycle5)) == 2

    # Полный граф K4: 4 цвета, максимальная клика — все 4 вершины
    complete4 = build_graph([
        ("A", "B"), ("A", "C"), ("A", "D"),
        ("B", "C"), ("B", "D"), ("C", "D"),
    ])
    complete_coloring = greedy_coloring(complete4)
    assert is_valid_coloring(complete4, complete_coloring)
    assert count_colors(complete_coloring) == 4
    assert len(maximum_clique(complete4)) == 4

    # Двудольный граф: 2 цвета, клика не больше 2
    bipartite = build_graph([
        ("A", "X"), ("A", "Y"), ("B", "X"), ("B", "Y"), ("C", "X"),
    ])
    bipartite_coloring = greedy_coloring(bipartite)
    assert is_valid_coloring(bipartite, bipartite_coloring)
    assert count_colors(bipartite_coloring) == 2
    assert len(maximum_clique(bipartite)) == 2

    # Граф с несколькими треугольниками: максимальная клика размера 3
    graph = build_graph([
        ("A", "B"), ("A", "C"), ("B", "C"),
        ("B", "D"), ("C", "D"),
        ("C", "E"), ("D", "E"),
    ])
    coloring = greedy_coloring(graph)
    assert is_valid_coloring(graph, coloring)
    assert count_colors(coloring) == 3

    clique = maximum_clique(graph)
    assert is_clique(graph, clique)
    assert len(clique) == 3

    # Проверка валидаторов
    assert not is_clique(graph, ["A", "D"])
    assert not is_valid_coloring(graph, {vertex: 0 for vertex in graph})

    print("self-tests: ok")


def _demo() -> None:
    edges = [
        ("A", "B"), ("A", "C"),
        ("B", "C"), ("B", "D"),
        ("C", "D"), ("C", "E"),
        ("D", "E"), ("D", "F"),
        ("E", "F"),
    ]
    graph = build_graph(edges)

    print("\n--- Граф ---")
    for vertex in sorted(graph):
        print(f"  {vertex}: {', '.join(sorted(graph[vertex]))}")

    print("\n--- Жадная раскраска ---")
    coloring = greedy_coloring(graph)
    for vertex in sorted(coloring):
        print(f"  {vertex} -> цвет {coloring[vertex]}")
    print("  использовано цветов:", count_colors(coloring))
    print("  раскраска корректна:", is_valid_coloring(graph, coloring))

    print("\n--- Максимальная клика ---")
    clique = maximum_clique(graph)
    print("  вершины:", sorted(clique))
    print("  размер:", len(clique))
    print("  это клика:", is_clique(graph, clique))


if __name__ == "__main__":
    _self_test()
    _demo()
