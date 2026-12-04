"""Задание 2: убывающая (max) куча из произвольного дерева + пирамидальная сортировка.

Термины:
  * «убывающая куча» здесь = max-heap: значение в родителе >= значений детей,
    поэтому максимум всегда в корне.
  * min-heap (родитель <= детей) получается тем же кодом с другим компаратором.

Что внутри:
  1. heapify_tree(root)          — на месте превращает ЛЮБОЕ двоичное дерево
                                   в max-кучу, сохраняя форму; O(n).
  2. build_heap_from_tree(root)  — собирает значения дерева и строит из них
                                   кучу-массив (полное дерево); O(n).
  3. heapsort(array)             — пирамидальная сортировка; O(n log n).
"""

from __future__ import annotations

import operator
import random
from dataclasses import dataclass
from typing import Callable, Iterator, Optional


# --------------------------------------------------------------------------
# 1. Куча в массиве: узел i имеет детей 2i+1 и 2i+2
# --------------------------------------------------------------------------

Comparator = Callable[[int, int], bool]


def _sift_down(a: list[int], i: int, n: int, above: Comparator) -> None:
    """Опускает a[i] вниз, пока он «выше» своих детей по правилу above."""
    while True:
        left = 2 * i + 1
        right = left + 1
        top = i
        if left < n and above(a[left], a[top]):
            top = left
        if right < n and above(a[right], a[top]):
            top = right
        if top == i:
            return
        a[i], a[top] = a[top], a[i]
        i = top


def _sift_up(a: list[int], i: int, above: Comparator) -> None:
    """Поднимает a[i] вверх, пока он «выше» родителя."""
    while i > 0:
        parent = (i - 1) // 2
        if not above(a[i], a[parent]):
            return
        a[i], a[parent] = a[parent], a[i]
        i = parent


def heapify(a: list[int], *, max_heap: bool = True) -> list[int]:
    """Строит кучу на месте за O(n) (алгоритм Флойда, снизу вверх).

    Идём от последнего внутреннего узла к корню и «просеиваем» вниз.
    Хотя каждый спуск стоит O(log n), суммарно получается O(n):
    большинство узлов находятся у самого дна и почти не двигаются.
    """
    above = operator.gt if max_heap else operator.lt
    n = len(a)
    for i in range(n // 2 - 1, -1, -1):
        _sift_down(a, i, n, above)
    return a


def is_heap(a: list[int], *, max_heap: bool = True) -> bool:
    """Проверка свойства кучи для массива."""
    for i in range(1, len(a)):
        parent = (i - 1) // 2
        if max_heap and a[parent] < a[i]:
            return False
        if not max_heap and a[parent] > a[i]:
            return False
    return True


def heapsort(a: list[int], *, descending: bool = False) -> list[int]:
    """Пирамидальная сортировка. Возвращает новый список, вход не меняется.

    ascending  -> max-куча: максимум меняем с последним элементом и «забываем» его.
    descending -> min-куча: то же самое, но в конец уходит минимум.
    """
    data = list(a)
    n = len(data)
    max_heap = not descending
    above = operator.gt if max_heap else operator.lt

    heapify(data, max_heap=max_heap)
    for end in range(n - 1, 0, -1):
        data[0], data[end] = data[end], data[0]   # корень (экстремум) — в конец
        _sift_down(data, 0, end, above)           # восстанавливаем кучу в [0, end)
    return data


# --------------------------------------------------------------------------
# 2. Куча из произвольного дерева
# --------------------------------------------------------------------------

@dataclass
class Node:
    value: int
    left: Optional["Node"] = None
    right: Optional["Node"] = None


def _sift_down_tree(node: Node) -> None:
    """Просеивание вниз по связям дерева (а не по индексам)."""
    while True:
        big = node
        if node.left is not None and node.left.value > big.value:
            big = node.left
        if node.right is not None and node.right.value > big.value:
            big = node.right
        if big is node:
            return
        node.value, big.value = big.value, node.value
        node = big


def heapify_tree(root: Optional[Node]) -> Optional[Node]:
    """Превращает ЛЮБОЕ двоичное дерево в max-кучу на месте.

    Свойство кучи: parent.value >= child.value для всех рёбер.
    Форма дерева не меняется — переставляются только значения.

    Пост-обход (левый, правый, узел) + просеивание вниз, поэтому к моменту
    обработки узла оба его поддерева уже являются кучами. O(n).

    Обход итеративный: рекурсия упала бы на «бамбуковом» дереве глубины > 1000.
    """
    if root is None:
        return None

    stack: list[tuple[Node, bool]] = [(root, False)]
    while stack:
        node, visited = stack.pop()
        if not visited:
            stack.append((node, True))
            if node.right is not None:
                stack.append((node.right, False))
            if node.left is not None:
                stack.append((node.left, False))
        else:
            _sift_down_tree(node)
    return root


def collect_values(root: Optional[Node]) -> list[int]:
    """Значения дерева в порядке обхода в ширину (BFS)."""
    if root is None:
        return []
    out: list[int] = []
    queue = [root]
    for node in queue:          # список растёт во время итерации — это BFS
        out.append(node.value)
        if node.left is not None:
            queue.append(node.left)
        if node.right is not None:
            queue.append(node.right)
    return out


def build_heap_from_tree(root: Optional[Node], *, max_heap: bool = True) -> list[int]:
    """Собирает кучу-массив из произвольного дерева за O(n).

    Куча в массиве — это всегда полное дерево, поэтому произвольную форму
    сохранить нельзя: забираем значения и строим кучу заново.
    Если форму нужно сохранить — используй heapify_tree().
    """
    return heapify(collect_values(root), max_heap=max_heap)


def is_heap_tree(node: Optional[Node]) -> bool:
    """Проверка свойства max-кучи для дерева любой формы (итеративно)."""
    if node is None:
        return True
    stack = [node]
    while stack:
        current = stack.pop()
        for child in (current.left, current.right):
            if child is None:
                continue
            if child.value > current.value:
                return False
            stack.append(child)
    return True


# --------------------------------------------------------------------------
# Вспомогательное: генерация деревьев для демонстрации и тестов
# --------------------------------------------------------------------------

def complete_tree(values: list[int]) -> Optional[Node]:
    """Дерево из массива как из кучи: i -> дети 2i+1, 2i+2."""
    if not values:
        return None
    nodes = [Node(v) for v in values]
    for i, node in enumerate(nodes):
        left, right = 2 * i + 1, 2 * i + 2
        if left < len(nodes):
            node.left = nodes[left]
        if right < len(nodes):
            node.right = nodes[right]
    return nodes[0]


def skewed_tree(values: list[int]) -> Optional[Node]:
    """«Бамбук»: каждый следующий узел — левый ребёнок предыдущего."""
    root = None
    for v in reversed(values):
        root = Node(v, left=root)
    return root


def random_tree(n: int, rng: random.Random) -> Optional[Node]:
    """Случайная форма дерева с n узлами."""
    if n == 0:
        return None
    root = Node(rng.randint(-99, 99))
    free = [(root, "left"), (root, "right")]
    for _ in range(n - 1):
        parent, side = free.pop(rng.randrange(len(free)))
        child = Node(rng.randint(-99, 99))
        setattr(parent, side, child)
        free.append((child, "left"))
        free.append((child, "right"))
    return root


def edges(node: Optional[Node]) -> Iterator[tuple[int, int]]:
    """Все рёбра (родитель, ребёнок) — удобно для печати и проверок."""
    if node is None:
        return
    stack = [node]
    while stack:
        current = stack.pop()
        for child in (current.left, current.right):
            if child is not None:
                yield current.value, child.value
                stack.append(child)


# --------------------------------------------------------------------------
# Самопроверка и демонстрация
# --------------------------------------------------------------------------

def _self_test() -> None:
    rng = random.Random(42)

    # --- сортировка на массивах ---
    cases = [[], [1], [2, 1], [1, 1, 1], [3, 1, 2], list(range(20)),
             [5, -1, 0, 5, 3, -1, 9]]
    for case in cases:
        original = list(case)
        asc = heapsort(case)
        desc = heapsort(case, descending=True)
        assert asc == sorted(case), (case, asc)
        assert desc == sorted(case, reverse=True), (case, desc)
        assert case == original, "heapsort не должен менять входной список"
    for _ in range(200):
        case = [rng.randint(-100, 100) for _ in range(rng.randint(0, 60))]
        assert heapsort(case) == sorted(case)
        assert heapsort(case, descending=True) == sorted(case, reverse=True)

    # --- build_heap_from_tree ---
    for values in ([], [1], [4, 1, 7, 3, 9, 2, 8], [1, 2, 3, 4, 5, 6, 7]):
        for shape in (complete_tree, skewed_tree):
            root = shape(values)
            heap = build_heap_from_tree(root)
            assert is_heap(heap), (values, heap)
            assert sorted(heap) == sorted(values)      # ничего не потеряли
            assert collect_values(root) == values      # дерево не изменилось

    # --- heapify_tree на произвольной форме ---
    for _ in range(100):
        n = rng.randint(0, 40)
        root = random_tree(n, rng)
        before = sorted(collect_values(root))
        heapify_tree(root)
        assert is_heap_tree(root), before
        assert sorted(collect_values(root)) == before  # только перестановка

    # --- «бамбук» глубиной 5000: итеративный обход не падает ---
    root = skewed_tree(list(range(5000)))
    heapify_tree(root)
    assert is_heap_tree(root)
    assert root is not None and root.value == 4999

    print("self-tests: ok")


def _demo() -> None:
    print("\n--- Пример 1: произвольное дерево -> max-куча (форма сохранена) ---")
    root = complete_tree([4, 1, 7, 3, 9, 2, 8])
    print("до:     ", collect_values(root))
    heapify_tree(root)
    print("после:  ", collect_values(root))
    print("корень (максимум):", root.value)
    print("рёбра (родитель -> ребёнок):", list(edges(root)))

    print("\n--- Пример 2: «бамбук» -> куча -> сортировка ---")
    root = skewed_tree([5, 3, 8, 1, 9, 2])
    print("исходное дерево (BFS):", collect_values(root))
    heap = build_heap_from_tree(root)
    print("куча-массив:          ", heap)
    print("по возрастанию:       ", heapsort(heap))
    print("по убыванию:          ", heapsort(heap, descending=True))


if __name__ == "__main__":
    _self_test()
    _demo()
