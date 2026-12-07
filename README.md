# Алгоритмы и структуры данных

Учебные задания, по одной папке на задание. В каждом есть свой `README.md`
с постановкой и разбором, и запускаемый файл с самотестами.

| № | Задание | Папка | Запуск |
|---|---|---|---|
| 1 | Бинарное дерево поиска: сбалансированное BST из массива (медиана → половины → рекурсия) | [`task-binary-tree/`](task-binary-tree) | `python task-binary-tree/balanced_bst.py` |
| 2 | Куча: убывающая (max) куча из произвольного дерева + пирамидальная сортировка | [`task-heap/`](task-heap) | `python task-heap/heap.py` |
| 3 | Топологическая сортировка: алгоритм Кана (BFS по входящим степеням) | [`task-sorting/`](task-sorting) | `python task-sorting/toposort.py` |
| 4 | Очередь с приоритетом на двоичной куче | [`task-priority-queue/`](task-priority-queue) | `python task-priority-queue/priority_queue.py` |
| 5 | Повторения в массиве (4 подхода) + хеш-таблица: открытая и закрытая адресация | [`task-duplicates-hashing/`](task-duplicates-hashing) | `python task-duplicates-hashing/solutions.py` |
| 6 | Задержки в сети: кратчайшие пути от всех точек входа за O(r) | [`task-network-delays/`](task-network-delays) | `python task-network-delays/network_delays.py` |
| 7 | Алгоритм Прима: минимальное остовное дерево | [`task-prim/`](task-prim) | `python task-prim/prim.py` |
| 8 | Алгоритм Краскала: минимальное остовное дерево через DSU | [`task-kruskal/`](task-kruskal) | `python task-kruskal/kruskal.py` |
| 9 | Алгоритм Беллмана — Форда: кратчайшие пути с отрицательными весами | [`task-bellman-ford/`](task-bellman-ford) | `python task-bellman-ford/bellman_ford.py` |
| 10 | Алгоритм Флойда — Уоршелла: все пары кратчайших путей | [`task-floyd-warshall/`](task-floyd-warshall) | `python task-floyd-warshall/floyd_warshall.py` |
| 11 | Итоговая практическая работа 2: задачи на хэш-таблицы (слова из первой строки, Two Sum) | [`task-final-practical-work-2/`](task-final-practical-work-2) | `python task-final-practical-work-2/hash_tables.py` |
| 12 | Итоговая практическая работа 3: жадная раскраска графа и поиск максимальной клики | [`task-final-practical-work-3/`](task-final-practical-work-3) | `python task-final-practical-work-3/graph_algorithms.py` |

Требуется Python 3.10+ (используются `list[int]`, `int | None`).
Внешних зависимостей нет.

## Структура

```
.
├── README.md
├── .gitignore
├── task-binary-tree/
│   ├── README.md
│   └── balanced_bst.py
├── task-heap/
│   ├── README.md
│   └── heap.py
├── task-sorting/
│   ├── README.md
│   └── toposort.py
├── task-priority-queue/
│   ├── README.md
│   └── priority_queue.py
├── task-duplicates-hashing/
│   ├── README.md
│   └── solutions.py
├── task-network-delays/
│   ├── README.md
│   └── network_delays.py
├── task-prim/
│   ├── README.md
│   └── prim.py
├── task-kruskal/
│   ├── README.md
│   └── kruskal.py
├── task-bellman-ford/
│   ├── README.md
│   └── bellman_ford.py
├── task-floyd-warshall/
│   ├── README.md
│   └── floyd_warshall.py
├── task-final-practical-work-2/
│   ├── README.md
│   └── hash_tables.py
└── task-final-practical-work-3/
    ├── README.md
    └── graph_algorithms.py
```
