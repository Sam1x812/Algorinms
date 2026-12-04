"""Задание 5: повторения в массиве и хеш-таблица (открытая/закрытая адресация).

Часть 1 — четыре способа ответить на вопрос «есть ли в массиве два одинаковых
элемента»: перебор, сортировка, хеш-множество и подсчёт для значений <= k.

Часть 2 — вставка ключей A = [67, 13, 49, 24, 40, 33, 58] в таблицу размера 9
с хеш-функцией h(k) = (11k + 4) mod 9 двумя способами: открытая адресация
(линейное пробирование) и закрытая адресация (цепочки).
"""

from __future__ import annotations

KEYS = [67, 13, 49, 24, 40, 33, 58]
SIZE = 9


# --------------------------------------------------------------------------
# Часть 1. Повторения в массиве
# --------------------------------------------------------------------------

def duplicates_bruteforce(a: list[int]) -> bool:
    """O(n^2): сравниваем все пары элементов."""
    for i in range(len(a)):
        for j in range(i + 1, len(a)):
            if a[i] == a[j]:
                return True
    return False


def duplicates_sort(a: list[int]) -> bool:
    """O(n log n): сортируем и смотрим на соседние элементы."""
    ordered = sorted(a)
    return any(ordered[i] == ordered[i - 1] for i in range(1, len(ordered)))


def duplicates_hash(a: list[int]) -> bool:
    """Ожидаемое O(n): складываем встреченные элементы в множество."""
    seen: set[int] = set()
    for value in a:
        if value in seen:
            return True
        seen.add(value)
    return False


def duplicates_counting(a: list[int], k: int) -> bool:
    """O(k) при n <= k и всех значениях <= k: массив флагов размера k + 1."""
    seen = [False] * (k + 1)
    for value in a:
        if seen[value]:
            return True
        seen[value] = True
    return False


# --------------------------------------------------------------------------
# Часть 2. Хеш-таблица
# --------------------------------------------------------------------------

def hash_slot(key: int, size: int = SIZE) -> int:
    """h(k) = (11k + 4) mod size."""
    return (11 * key + 4) % size


def build_open_addressing(keys: list[int], size: int = SIZE) -> list[int | None]:
    """Открытая адресация: коллизию решаем линейным пробированием (+1 по кругу)."""
    table: list[int | None] = [None] * size
    for key in keys:
        slot = hash_slot(key, size)
        while table[slot] is not None:
            slot = (slot + 1) % size
        table[slot] = key
    return table


def build_chaining(keys: list[int], size: int = SIZE) -> list[list[int]]:
    """Закрытая адресация: все ключи с одним хешем лежат в списке (цепочке)."""
    table: list[list[int]] = [[] for _ in range(size)]
    for key in keys:
        table[hash_slot(key, size)].append(key)
    return table


# --------------------------------------------------------------------------
# Печать
# --------------------------------------------------------------------------

def _print_open_addressing(table: list[int | None]) -> None:
    print("  индекс: " + "".join(f"{i:>4}" for i in range(len(table))))
    cells = "".join(f"{'—' if v is None else v:>4}" for v in table)
    print("  ключ:   " + cells)


def _print_chaining(table: list[list[int]]) -> None:
    for index, chain in enumerate(table):
        body = " -> ".join(map(str, chain)) if chain else "—"
        print(f"  [{index}] {body}")


# --------------------------------------------------------------------------
# Самопроверка и демонстрация
# --------------------------------------------------------------------------

def _self_test() -> None:
    for array in ([], [1], [1, 2], [1, 2, 1], [5, 5], [1, 2, 3, 4], [3, 1, 3]):
        expected = len(set(array)) != len(array)
        assert duplicates_bruteforce(array) is expected
        assert duplicates_sort(array) is expected
        assert duplicates_hash(array) is expected

    assert duplicates_counting([1, 2, 3, 3], 3)
    assert not duplicates_counting([1, 2, 3], 3)

    # h(k) = (11k + 4) mod 9 для наших ключей даёт только 3 и 7
    assert [hash_slot(key) for key in KEYS] == [3, 3, 3, 7, 3, 7, 3]

    open_table = build_open_addressing(KEYS)
    assert open_table == [58, None, None, 67, 13, 49, 40, 24, 33]
    assert sorted(v for v in open_table if v is not None) == sorted(KEYS)

    chained = build_chaining(KEYS)
    assert chained[3] == [67, 13, 49, 40, 58]
    assert chained[7] == [24, 33]
    assert sum(map(len, chained)) == len(KEYS)

    print("self-tests: ok")


def _demo() -> None:
    print("\n--- Часть 1. Повторения в массиве ---")
    samples = [
        ([3, 8, 3], "есть повтор"),
        ([1, 2, 3, 4], "повторов нет"),
        ([], "пустой массив"),
    ]
    for array, comment in samples:
        print(f"  {array!s:<16} brute={duplicates_bruteforce(array)!s:<5} "
              f"sort={duplicates_sort(array)!s:<5} hash={duplicates_hash(array)!s:<5} "
              f"({comment})")

    print("\n--- Часть 2. Хеш-таблица, h(k) = (11k + 4) mod 9 ---")
    print("  ключи:", KEYS)
    print("  h(k): ", [hash_slot(key) for key in KEYS])

    print("\n  Открытая адресация (линейное пробирование):")
    _print_open_addressing(build_open_addressing(KEYS))

    print("\n  Закрытая адресация (цепочки):")
    _print_chaining(build_chaining(KEYS))


if __name__ == "__main__":
    _self_test()
    _demo()
