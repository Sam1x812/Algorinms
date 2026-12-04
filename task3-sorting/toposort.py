"""Задание 3: топологическая сортировка алгоритмом Кана.

Алгоритм Кана (Kahn, 1962) — это обход в ширину по входящим степеням:

  1. считаем indegree (входящую степень) каждой вершины;
  2. все вершины с indegree = 0 кладём в очередь — их ничто не блокирует;
  3. достаём вершину, дописываем её в ответ и «удаляем» исходящие рёбра,
     уменьшая indegree соседей; сосед, у которого степень стала 0, — в очередь;
  4. если в ответ попало меньше V вершин — оставшиеся образуют цикл.

Сложность O(V + E) по времени и памяти, рекурсии нет — глубокие графы не страшны.

Что внутри:
  1. kahn_toposort(graph)          — порядок вершин или CycleError.
  2. kahn_layers(graph)            — тот же обход, но слоями: вершины одного
                                     слоя независимы и могут выполняться параллельно.
  3. is_topological_order(...)     — проверка готового порядка.
  4. has_cycle(graph)              — есть ли цикл.
"""

from __future__ import annotations

from collections import deque
from collections.abc import Iterable, Mapping
from typing import Hashable, TypeVar

Node = TypeVar("Node", bound=Hashable)
Edge = tuple[Node, Node]

# Граф можно задать двумя способами:
#   * словарём смежности: {вершина: [соседи, ...]};
#   * списком рёбер:      [(откуда, куда), ...].
GraphLike = Mapping[Node, Iterable[Node]] | Iterable[Edge]


class CycleError(ValueError):
    """Граф содержит цикл, поэтому топологического порядка не существует.

    remaining — вершины, у которых после работы алгоритма осталась
    ненулевая входящая степень: сам цикл и всё, что от него зависит.
    """

    def __init__(self, remaining: Iterable[Node]) -> None:
        self.remaining = list(remaining)
        shown = ", ".join(map(repr, self.remaining[:10]))
        if len(self.remaining) > 10:
            shown += ", ..."
        super().__init__(f"граф содержит цикл; не отсортированы вершины: [{shown}]")


# --------------------------------------------------------------------------
# 1. Подготовка: список смежности + входящие степени
# --------------------------------------------------------------------------

def _normalize(graph: GraphLike) -> tuple[dict[Node, list[Node]], dict[Node, int]]:
    """Приводит оба формата графа к (список смежности, входящие степени).

    Вершины, которые встречаются только как цели рёбер, тоже попадают в граф:
    у них просто нет исходящих рёбер. Порядок вершин сохраняется как во входе,
    поэтому результат детерминирован.
    """
    edges: list[Edge] = []
    order: dict[Node, None] = {}          # dict как упорядоченное множество

    if isinstance(graph, Mapping):
        for node, neighbours in graph.items():
            order.setdefault(node, None)
            for neighbour in neighbours:
                order.setdefault(neighbour, None)
                edges.append((node, neighbour))
    else:
        for source, target in graph:
            order.setdefault(source, None)
            order.setdefault(target, None)
            edges.append((source, target))

    adjacency: dict[Node, list[Node]] = {node: [] for node in order}
    indegree: dict[Node, int] = {node: 0 for node in order}
    for source, target in edges:
        adjacency[source].append(target)
        indegree[target] += 1
    return adjacency, indegree


# --------------------------------------------------------------------------
# 2. Алгоритм Кана
# --------------------------------------------------------------------------

def kahn_toposort(graph: GraphLike) -> list[Node]:
    """Топологическая сортировка алгоритмом Кана.

    Возвращает список вершин, в котором каждое ребро u -> v идёт слева
    направо (u раньше v). Если граф содержит цикл — возбуждает CycleError.

    Повторные рёбра допустимы: они просто дважды увеличивают indegree
    и дважды же уменьшают его при удалении вершины.
    """
    adjacency, indegree = _normalize(graph)

    queue = deque(node for node, degree in indegree.items() if degree == 0)
    order: list[Node] = []

    while queue:
        node = queue.popleft()
        order.append(node)
        for neighbour in adjacency[node]:
            indegree[neighbour] -= 1
            if indegree[neighbour] == 0:
                queue.append(neighbour)

    if len(order) != len(indegree):
        # Всё, что не удалось снять, «держит» друг друга — это цикл.
        stuck = (node for node, degree in indegree.items() if degree > 0)
        raise CycleError(stuck)
    return order


def kahn_layers(graph: GraphLike) -> list[list[Node]]:
    """Разбиение на слои: вершины одного слоя не зависят друг от друга.

    Это тот же Кан, но очередь обрабатывается «волнами»: сначала все вершины
    без зависимостей, потом те, у кого зависимости закрылись этим слоем, и т.д.
    Внутри слоя вершины можно выполнять параллельно. Если граф содержит цикл —
    CycleError.
    """
    adjacency, indegree = _normalize(graph)

    current = [node for node, degree in indegree.items() if degree == 0]
    layers: list[list[Node]] = []
    visited = 0

    while current:
        layers.append(current)
        visited += len(current)

        next_layer: list[Node] = []
        for node in current:
            for neighbour in adjacency[node]:
                indegree[neighbour] -= 1
                if indegree[neighbour] == 0:
                    next_layer.append(neighbour)
        current = next_layer

    if visited != len(indegree):
        stuck = (node for node, degree in indegree.items() if degree > 0)
        raise CycleError(stuck)
    return layers


def has_cycle(graph: GraphLike) -> bool:
    """True, если в графе есть цикл (алгоритм Кана снял не все вершины)."""
    adjacency, indegree = _normalize(graph)
    queue = deque(node for node, degree in indegree.items() if degree == 0)
    visited = 0
    while queue:
        node = queue.popleft()
        visited += 1
        for neighbour in adjacency[node]:
            indegree[neighbour] -= 1
            if indegree[neighbour] == 0:
                queue.append(neighbour)
    return visited != len(indegree)


def is_topological_order(graph: GraphLike, order: Iterable[Node]) -> bool:
    """Проверяет, что order — корректный топологический порядок графа.

    Порядок корректен, если в нём ровно по одному разу встречается каждая
    вершина графа и для каждого ребра u -> v выполняется position[u] < position[v].
    """
    adjacency, _ = _normalize(graph)

    position: dict[Node, int] = {}
    for index, node in enumerate(order):
        if node in position:
            return False                  # повтор вершины
        position[node] = index

    if position.keys() != adjacency.keys():
        return False                      # пропущены или лишние вершины

    return all(
        position[source] < position[target]
        for source, targets in adjacency.items()
        for target in targets
    )


# --------------------------------------------------------------------------
# Самопроверка и демонстрация
# --------------------------------------------------------------------------

def _random_dag(n: int, rng, probability: float = 0.25) -> dict[int, list[int]]:
    """Случайный ациклический граф: рёбра идут только от меньшего номера к большему."""
    return {
        i: [j for j in range(i + 1, n) if rng.random() < probability]
        for i in range(n)
    }


def _self_test() -> None:
    import random

    rng = random.Random(42)

    # --- пустой граф и тривиальные случаи ---
    assert kahn_toposort({}) == []
    assert kahn_layers({}) == []
    assert kahn_toposort({0: []}) == [0]
    assert kahn_toposort({0: [], 1: [], 2: []}) in ([0, 1, 2], [2, 1, 0], [0, 2, 1],
                                                   [1, 0, 2], [1, 2, 0], [2, 0, 1])
    assert kahn_toposort({0: [1]}) == [0, 1]          # 1 есть только как цель ребра
    assert kahn_toposort({0: [1, 1], 1: []}) == [0, 1]  # повторное ребро

    # --- цепочка и ветвление: порядок здесь единственный ---
    chain = {i: [i + 1] for i in range(9)}
    assert kahn_toposort(chain) == list(range(10))
    diamond = {0: [1, 2], 1: [3], 2: [3], 3: [4, 5], 4: [6], 5: [6]}
    assert kahn_toposort(diamond) == [0, 1, 2, 3, 4, 5, 6]

    # --- список рёбер вместо словаря ---
    assert kahn_toposort([(0, 1), (1, 2)]) == [0, 1, 2]
    assert kahn_toposort([("a", "b"), ("b", "c"), ("a", "c")]) == ["a", "b", "c"]

    # --- входные данные не меняются ---
    graph = {0: [1, 2], 1: [3], 2: [3], 3: []}
    snapshot = {node: list(neighbours) for node, neighbours in graph.items()}
    kahn_toposort(graph)
    kahn_layers(graph)
    assert graph == snapshot

    # --- циклы: 2 вершины, 3 вершины, петля, цикл за ациклическим префиксом ---
    for cyclic in ({0: [1], 1: [0]},
                   {0: [1], 1: [2], 2: [0]},
                   {0: [0]},
                   {0: [1], 1: [0], 2: [1], 3: []}):
        assert has_cycle(cyclic)
        try:
            kahn_toposort(cyclic)
        except CycleError as error:
            assert error.remaining and "цикл" in str(error)
        else:
            raise AssertionError(f"ожидался CycleError: {cyclic}")

    assert not has_cycle({0: [1], 1: [2]})
    assert not has_cycle({})

    # --- проверка готового порядка ---
    diamond_order = kahn_toposort(diamond)
    assert is_topological_order(diamond, diamond_order)
    assert not is_topological_order(diamond, list(reversed(diamond_order)))
    assert not is_topological_order(diamond, diamond_order[:-1])      # пропуск
    assert not is_topological_order(diamond, diamond_order + [0])     # повтор

    # --- слои: зависимости идут строго из более ранних слоёв ---
    layers = kahn_layers(diamond)
    assert [len(layer) for layer in layers] == [1, 2, 1, 2, 1], layers
    position = {node: depth for depth, layer in enumerate(layers) for node in layer}
    for source, targets in diamond.items():
        for target in targets:
            assert position[source] < position[target]
    flattened = [node for layer in layers for node in layer]
    assert is_topological_order(diamond, flattened)

    # --- случайные DAG: 300 графов, порядок всегда корректен ---
    for _ in range(300):
        n = rng.randint(0, 40)
        dag = _random_dag(n, rng)
        order = kahn_toposort(dag)
        assert len(order) == n
        assert is_topological_order(dag, order), (dag, order)
        assert not has_cycle(dag)

    # --- если в случайный DAG добавить обратное ребро, появляется цикл ---
    for _ in range(100):
        n = rng.randint(2, 30)
        dag = _random_dag(n, rng, probability=0.2)
        existing = [(source, target) for source, targets in dag.items()
                    for target in targets]
        if not existing:
            continue
        source, target = rng.choice(existing)
        dag.setdefault(target, []).append(source)   # target -> source замыкает цикл
        assert has_cycle(dag), (dag, source, target)
        try:
            kahn_toposort(dag)
        except CycleError:
            pass
        else:
            raise AssertionError(f"ожидался CycleError после добавления {target} -> {source}")

    # --- длинная цепочка: рекурсии нет, 20 000 вершин не роняют алгоритм ---
    n = 20_000
    deep = {i: [i + 1] for i in range(n - 1)}
    assert kahn_toposort(deep) == list(range(n))
    assert kahn_layers(deep) == [[i] for i in range(n)]

    print("self-tests: ok")


def _demo() -> None:
    print("\n--- Пример 1: учебный план (ребро = «должно быть раньше») ---")
    unlocks: dict[str, list[str]] = {
        "math": ["physics", "algorithms"],
        "physics": ["operating systems"],
        "algorithms": ["databases", "networks"],
        "networks": ["operating systems"],
        "databases": ["project"],
        "operating systems": ["project"],
        "project": [],
    }
    for course, following in unlocks.items():
        next_courses = ", ".join(following) if following else "—"
        print(f"  {course:<18} -> {next_courses}")

    order = kahn_toposort(unlocks)
    print("порядок:", " -> ".join(order))

    print("слои (внутри слоя курсы независимы):")
    for depth, layer in enumerate(kahn_layers(unlocks), start=1):
        print(f"  {depth}: {', '.join(layer)}")

    print("\n--- Пример 2: список рёбер и цикл ---")
    edges = [("a", "b"), ("b", "c"), ("c", "a"), ("d", "a"), ("e", "d")]
    try:
        kahn_toposort(edges)
    except CycleError as error:
        print("ошибка:", error)
        print("вершины, оставшиеся с входящей степенью > 0:", error.remaining)

    print("\n--- Пример 3: DAG из списка рёбер ---")
    edges = [(5, 2), (5, 0), (4, 0), (4, 1), (2, 3), (3, 1)]
    print("рёбра:", edges)
    print("порядок:", kahn_toposort(edges))


if __name__ == "__main__":
    _self_test()
    _demo()
