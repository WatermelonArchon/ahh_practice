"""
benchmark.py
   Генерирует массив, сортирует его и измеряет:
       - время работы (через time.perf_counter()
       - пиковое потребление памяти во время сортировки

Результаты сохраняются в results/results.csv

Есть два режима, которые задаются в самом
начале константами:
    - FULL_SIZES        - "честные" размеры по заданию
    - DEMO_SIZES         - уменьшенные размеры для быстрой демонстрации

По умолчанию используется DEMO_SIZES, чтобы прогон не длился вечность
Если есть лишнее время, которое не хочется тратить на что-то типа сериальчиков и прочих прелестей жизни - смените флаг USE_DEMO_SIZES на False
"""

import csv
import os
import sys
import time
import tracemalloc

sys.setrecursionlimit(10000)  # merge_sort и heap_sort рекурсивны

from sorting_algorithms import ALL_ALGORITHMS, QUADRATIC_ALGORITHMS
from data_generator import ALL_DATA_TYPES


# "честные" размеры массива по заданию(((
FULL_SIZES = [10, 500, 1000, 50000, 1_000_000]

# уменьшенные размеры для быстрой демонстрации
DEMO_SIZES = [10, 500, 1000, 5000, 20000]

USE_DEMO_SIZES = True   # False -> использовать FULL_SIZES (почти вечно, бесконечно и очень грустно)

# начиная с какого N мы пропускаем "квадратичные" алгоритмы
# (пузырёк, выбор, вставка), чтобы не ждать часами
QUADRATIC_ALGORITHMS_MAX_N = 1000

RESULTS_CSV_PATH = os.path.join(
    os.path.dirname(__file__), "..", "results", "results.csv"
)


def measure_one_run(sort_function, data):
    """
    Запускает один прогон сортировки и измеряет время и память

    Возвращает (elapsed_ms, peak_memory_kb):
        elapsed_ms      - время работы сортировки в миллисекундах
        peak_memory_kb  - пиковое использование памяти в килобайтах
                           (только то, что было выделено внутри вызова функции сортировки)
    """
    # начинаем отслеживать выделения памяти в куче (heap)
    tracemalloc.start()

    start_time = time.perf_counter()
    sort_function(data)
    end_time = time.perf_counter()

    # current - текущее использование памяти, peak - максимальное
    current, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()

    elapsed_ms = (end_time - start_time) * 1000
    peak_memory_kb = peak / 1024

    return elapsed_ms, peak_memory_kb


def run_benchmark():
    sizes = DEMO_SIZES if USE_DEMO_SIZES else FULL_SIZES

    rows = []  # сюда будем собирать строки для итогового csv-файла

    total_steps = 0
    done_steps = 0
    for n in sizes:
        for data_type_name in ALL_DATA_TYPES:
            for algo_name in ALL_ALGORITHMS:
                if algo_name in QUADRATIC_ALGORITHMS and n > QUADRATIC_ALGORITHMS_MAX_N:
                    continue
                total_steps += 1

    print(f"Всего запусков в этом эксперименте: {total_steps}")
    print(f"Используемые размеры N: {sizes}")
    print(f"(USE_DEMO_SIZES = {USE_DEMO_SIZES})")
    print("-" * 60)

    for n in sizes:
        for data_type_name, generator_func in ALL_DATA_TYPES.items():
            # генерируем массив целый один раз и используем его копию
            base_data = generator_func(n)

            for algo_name, algo_func in ALL_ALGORITHMS.items():
                # пропускаем медленные O(n^2) алгоритмы на больших N
                if algo_name in QUADRATIC_ALGORITHMS and n > QUADRATIC_ALGORITHMS_MAX_N:
                    continue

                data_copy = list(base_data)  # копия, чтобы не дышать на других
                elapsed_ms, peak_kb = measure_one_run(algo_func, data_copy)

                done_steps += 1
                print(
                    f"[{done_steps}/{total_steps}] "
                    f"N={n:>8} | {data_type_name:14s} | {algo_name:16s} "
                    f"| время={elapsed_ms:10.3f} мс | память={peak_kb:10.2f} КБ"
                )

                rows.append({
                    "N": n,
                    "data_type": data_type_name,
                    "algorithm": algo_name,
                    "time_ms": round(elapsed_ms, 4),
                    "memory_kb": round(peak_kb, 4),
                })

    # сохраняем всё в csv-файл
    os.makedirs(os.path.dirname(RESULTS_CSV_PATH), exist_ok=True)
    with open(RESULTS_CSV_PATH, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["N", "data_type", "algorithm", "time_ms", "memory_kb"])
        writer.writeheader()
        writer.writerows(rows)

    print("-" * 60)
    print(f"Готово! Результаты сохранены в {os.path.abspath(RESULTS_CSV_PATH)}")


if __name__ == "__main__":
    run_benchmark()
