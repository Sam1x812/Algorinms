"""Итоговая практическая работа 2: задачи на хэш-таблицы.

Задача 1. Даны две строки со словами. Найти слова, которые есть в первой
строке, но отсутствуют во второй. Сложность O(n + m).

Задача 2. Дан массив целых чисел nums и целевое число target. Найти индексы
двух элементов, которые в сумме дают target. Гарантируется, что решение
существует и единственно. Сложность O(n).

Обе задачи решены с помощью хэш-таблиц (set / dict в Python): поиск и вставка
в них в среднем выполняются за O(1).
"""

from __future__ import annotations


# --------------------------------------------------------------------------
# Задача 1. Слова из первой строки, которых нет во второй
# --------------------------------------------------------------------------

def words_only_in_first(first: str, second: str) -> list[str]:
    """Вернуть слова из first, которых нет в second.

    Порядок слов сохраняется (по первому вхождению), повторы не дублируются.
    Регистр учитывается: "Кот" и "кот" — разные слова.

    Сложность: O(n + m) по времени, O(m) по дополнительной памяти,
    где n — число слов в первой строке, m — во второй.
    """
    second_words = set(second.split())

    seen: set[str] = set()
    result: list[str] = []

    for word in first.split():
        if word not in second_words and word not in seen:
            seen.add(word)
            result.append(word)

    return result


# --------------------------------------------------------------------------
# Задача 2. Two Sum
# --------------------------------------------------------------------------

def two_sum(nums: list[int], target: int) -> list[int]:
    """Вернуть индексы двух элементов nums, сумма которых равна target.

    Гарантируется, что решение существует и единственно.
    Если решение не найдено, выбрасывается ValueError.

    Сложность: O(n) по времени, O(n) по дополнительной памяти.
    """
    # value -> его индекс
    seen: dict[int, int] = {}

    for index, value in enumerate(nums):
        complement = target - value
        if complement in seen:
            return [seen[complement], index]
        seen[value] = index

    raise ValueError("Решение не найдено")


# --------------------------------------------------------------------------
# Самотесты и демонстрация
# --------------------------------------------------------------------------

def _self_test() -> None:
    # Задача 1
    assert words_only_in_first("яблоко банан вишня груша", "банан груша") == [
        "яблоко",
        "вишня",
    ]
    assert words_only_in_first("кот пёс кот слон пёс", "слон") == ["кот", "пёс"]
    assert words_only_in_first("a b c", "") == ["a", "b", "c"]
    assert words_only_in_first("", "a b c") == []
    assert words_only_in_first("a b", "b a") == []
    assert words_only_in_first("Кот кот", "кот") == ["Кот"]

    # Задача 2
    assert two_sum([2, 7, 11, 15], 9) == [0, 1]
    assert two_sum([3, 2, 4], 6) == [1, 2]
    assert two_sum([3, 3], 6) == [0, 1]
    assert two_sum([-3, 4, 3, 90], 0) == [0, 2]
    assert two_sum([0, 4, 3, 0], 0) == [0, 3]

    try:
        two_sum([1, 2, 3], 100)
    except ValueError:
        pass
    else:
        raise AssertionError("ожидалось ValueError, когда решения нет")

    print("self-tests: ok")


def _demo() -> None:
    print("\n--- Задача 1. Слова только из первой строки ---")
    first = "яблоко банан вишня груша банан"
    second = "банан груша"
    print("  первая строка:", first)
    print("  вторая строка:", second)
    print("  результат:    ", words_only_in_first(first, second))

    print("\n--- Задача 2. Two Sum ---")
    nums = [2, 7, 11, 15]
    target = 9
    indices = two_sum(nums, target)
    i, j = indices
    print(f"  nums = {nums}, target = {target}")
    print(f"  ответ = {indices}, так как {nums[i]} + {nums[j]} = {target}")


if __name__ == "__main__":
    _self_test()
    _demo()
