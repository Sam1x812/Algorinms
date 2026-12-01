

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, Optional

IN_ORDER = "in_order"


@dataclass
class Node:
    value: int
    left: Optional["Node"] = None
    right: Optional["Node"] = None


def build_balanced(sorted_values: list[int], lo: int = 0, hi: Optional[int] = None) -> Optional[Node]:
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
авнение элементов не быстрее O(n log n) в общем случае.
    data = sorted(values)
    return build_balanced(data)


def in_order(node: Optional[Node]) -> list[int]:
    out: list[int] = []

    def walk(n: Optional[Node]) -> None:
        if n is None:
            return
        walk(n.left)
        out.append(n.value)
        walk(n.right)

    walk(node)
    return out


def height(node: Optional[Node]) -> int:
    """Высота в рёбрах: пустое дерево = -1, лист = 0."""
    if node is None:
        return -1
    return 1 + max(height(node.left), height(node.right))


def is_bst(node: Optional[Node], low: float = float("-inf"), high: float = float("inf")) -> bool:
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
            n = len(expected)
            min_h = n.bit_length() - 1
            assert height(root) == min_h, (values, height(root), min_h)
        print(f"n={len(expected):>2}  height={height(root):>2}  root={getattr(root, 'value', None)!r}  ok")


if __name__ == "__main__":
    _self_test()

    root = build_from_any(range(1, 16))
    print("\nКорень (=медиана):", root.value)
    print("Слева:", [n.value for n in (root.left, root.left.left, root.left.right)])
    print("Справа:", [n.value for n in (root.right, root.right.left, root.right.right)])
