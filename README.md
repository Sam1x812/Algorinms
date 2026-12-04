# Алгоритмы и структуры данных

Учебные задания, по одной папке на задание. В каждом есть свой `README.md`
с постановкой и разбором, и запускаемый файл с самотестами.

| № | Задание | Папка | Запуск |
|---|---|---|---|
| 1 | Бинарное дерево поиска: сбалансированное BST из массива (медиана → половины → рекурсия) | [`task1-binary-tree/`](task1-binary-tree) | `python task1-binary-tree/balanced_bst.py` |
| 2 | Куча: убывающая (max) куча из произвольного дерева + пирамидальная сортировка | [`task2-heap/`](task2-heap) | `python task2-heap/heap.py` |
| 3 | Топологическая сортировка: алгоритм Кана (BFS по входящим степеням) | [`task3-sorting/`](task3-sorting) | `python task3-sorting/toposort.py` |

Требуется Python 3.10+ (используются `list[int]`, `int | None`).
Внешних зависимостей нет.

## Структура

```
.
├── README.md
├── .gitignore
├── task1-binary-tree/
│   ├── README.md
│   └── balanced_bst.py
├── task2-heap/
│   ├── README.md
│   └── heap.py
└── task3-sorting/
    ├── README.md
    └── toposort.py
```
