"""Задание: очередь с приоритетом на двоичной куче.

`push(item, priority)` кладёт элемент, `pop()` достаёт элемент с наименьшим
приоритетом. Внутри — стандартная куча из `heapq`, поэтому обе операции
работают за O(log n), а просмотр минимума — за O(1).
"""

from __future__ import annotations

import heapq
from itertools import count
from typing import Generic, TypeVar

T = TypeVar("T")


class PriorityQueue(Generic[T]):
    """Очередь с приоритетом: меньшее число — раньше из очереди."""

    def __init__(self) -> None:
        # (приоритет, порядок добавления, значение)
        # счётчик нужен, чтобы элементы с равным приоритетом выходили по очереди
        # и чтобы не сравнивать сами значения (они могут быть несравнимыми).
        self._heap: list[tuple[float, int, T]] = []
        self._order = count()

    def push(self, item: T, priority: float) -> None:
        heapq.heappush(self._heap, (priority, next(self._order), item))

    def pop(self) -> T:
        if not self._heap:
            raise IndexError("очередь пуста")
        return heapq.heappop(self._heap)[2]

    def peek(self) -> T:
        if not self._heap:
            raise IndexError("очередь пуста")
        return self._heap[0][2]

    def is_empty(self) -> bool:
        return not self._heap

    def __len__(self) -> int:
        return len(self._heap)


def _self_test() -> None:
    queue: PriorityQueue[str] = PriorityQueue()
    assert queue.is_empty() and len(queue) == 0

    queue.push("средне", 5)
    queue.push("важно", 1)
    queue.push("потом", 9)
    queue.push("тоже важно", 1)
    assert len(queue) == 4
    assert queue.peek() == "важно"

    # при равном приоритете — порядок добавления (FIFO)
    assert [queue.pop() for _ in range(4)] == ["важно", "тоже важно", "средне", "потом"]
    assert queue.is_empty()

    # отрицательные приоритеты и числа как значения
    numbers: PriorityQueue[int] = PriorityQueue()
    for value, priority in [(10, 0), (-5, -3), (7, 2)]:
        numbers.push(value, priority)
    assert numbers.pop() == -5
    assert numbers.pop() == 10

    # пустая очередь
    try:
        queue.pop()
    except IndexError:
        pass
    else:
        raise AssertionError("pop() из пустой очереди должен падать")

    print("self-tests: ok")


def _demo() -> None:
    tasks = [
        ("полить цветы", 5),
        ("починить прод", 0),
        ("ответить на письмо", 3),
        ("посмотреть сериал", 9),
        ("сдать задание", 1),
    ]
    queue: PriorityQueue[str] = PriorityQueue()
    for task, priority in tasks:
        queue.push(task, priority)

    print("\n--- Задачи по приоритету ---")
    for task, priority in tasks:
        print(f"  {priority}: {task}")
    print("порядок выполнения:")
    while not queue.is_empty():
        print("  -", queue.pop())


if __name__ == "__main__":
    _self_test()
    _demo()
