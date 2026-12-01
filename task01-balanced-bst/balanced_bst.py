"""Сбалансированное BST из массива: медиана -> левое/правое поддерево -> рекурсия."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, Optional


@dataclass
class Node:
    value: int
    left: Optional["Node"] = None
    right: Optional["Node"] = None


def build_balanced(sorted_values: list[int], lo: int = 0, hi: Optional[int] = None) -> Optional[Node]:
    """Строит BST минимальной высоты из ОТСОРТИРОВАННОГО массива.

    Шаги:
      1) берём медиану отрезка [lo, hi] и делаем её корнем;
      2) всё, что левее медианы, уходит в левое поддерево,
         всё, что правее, — в правое;
      3) рекурсивно повторяем для половин.

    Работаем по индексам, без копирования подмассивов: O(n) времени, O(log n) стека.
    """
    if hi is None:
        hi = len(sorted_values) - 1
    if lo > hi:
        return None

    mid = (lo + hi) // 2                      # медиана отрезка
    node = Node(sorted_values[mid])           # 1) медиана — в корень

    node.left = build_balanced(sorted_values, lo, mid - 1)   # 2а) меньшие
    node.right = build_balanced(sorted_values, mid + 1, hi)  # 2б) большие

    return node


def build_from_any(values: Iterable[int]) -> Optional[Node]:
    """Входной массив может быть неотсортированным: сортируем и строим.

    Важно: без сортировки «медиана» не имеет смысла — BST требует порядка,
    а сравнение элементов не быстрее O(n log n) в общем случае.
    """
    data = sorted(values)
    return build_balanced(data)


def in_order(node: Optional[Node]) -> list[int]:
    """Симметричный обход: для корректного BST даёт отсортированный массив."""
    out: list[int] = []
    stack: list[Node] = []
    current = node
    while stack or current is not None:
        while current is not None:
            stack.append(current)
            current = current.left
        current = stack.pop()
        out.append(current.value)
        current = current.right
    return out


def height(node: Optional[Node]) -> int:
    """Высота в рёбрах: пустое дерево = -1, лист = 0."""
    if node is None:
        return -1
    return 1 + max(height(node.left), height(node.right))


def is_bst(node: Optional[Node], low: float = float("-inf"), high: float = float("inf")) -> bool:
    """Проверка BST с допуском дубликатов (слева <=, справа >=)."""
    if node is None:
        return True
    if not (low <= node.value <= high):
        return False
    return is_bst(node.left, low, node.value) and is_bst(node.right, node.value, high)


def _self_test() -> None:
    for values in ([], [1], [1, 2], [1, 2, 3], list(range(10)), [5, 1, 9, 3, 7, 3, 8]):
        root = build_from_any(values)
        expected = sorted(values)
        assert in_order(root) == expected, (values, in_order(root))
        assert is_bst(root), values
        if expected:
            # Минимально возможная высота (в рёбрах) = ceil(log2(n + 1)) - 1
            n = len(expected)
            min_h = n.bit_length() - 1
            assert height(root) == min_h, (values, height(root), min_h)
        print(f"n={len(expected):>2}  height={height(root):>2}  root={getattr(root, 'value', None)!r}  ok")


def _demo() -> None:
    # Пример: 1..15 -> идеально сбалансированное дерево
    root = build_from_any(range(1, 16))
    print("\nКорень (=медиана):", root.value)
    print("Слева:", [n.value for n in (root.left, root.left.left, root.left.right)])
    print("Справа:", [n.value for n in (root.right, root.right.left, root.right.right)])


if __name__ == "__main__":
    _self_test()
    _demo()
