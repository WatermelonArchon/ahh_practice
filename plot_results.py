"""
plot_results.py

Читает файл results/results.csv (который создаёт benchmark.py) и строит
несколько графиков при помощи библиотеки matplotlib. Все графики
сохраняются в формате .png в папку img/

Строим такие графики:
    1) Время сортировки от N для типа данных "random" - отдельная линия
       для каждого алгоритма (в двух версиях: обычная и log-log шкала,
       чтобы было видно и "быстрые", и "медленные" алгоритмы).
    2) Сравнение алгоритмов на разных типах входных данных (random /
       sorted / reversed / almost_sorted) - по одному графику на
       алгоритм, чтобы увидеть, насколько тип данных влияет на скорость
       (особенно заметно для quick_sort и insertion_sort).
    3) Потребление памяти от N для каждого алгоритма (random данные).

КАК ЗАПУСТИТЬ:
    python3 plot_results.py
(нужно, чтобы перед этим уже был запущен benchmark.py и существовал
results/results.csv)
"""

import csv
import os
from collections import defaultdict

import matplotlib
matplotlib.use("Agg")  # рисуем в файл, без графического окна
import matplotlib.pyplot as plt

RESULTS_CSV_PATH = os.path.join(os.path.dirname(__file__), "..", "results", "results.csv")
IMG_DIR = os.path.join(os.path.dirname(__file__), "..", "img")


def load_results():
    """Читаем csv-файл в простой список словарей."""
    rows = []
    with open(RESULTS_CSV_PATH, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            rows.append({
                "N": int(row["N"]),
                "data_type": row["data_type"],
                "algorithm": row["algorithm"],
                "time_ms": float(row["time_ms"]),
                "memory_kb": float(row["memory_kb"]),
            })
    return rows


def plot_time_vs_n_for_data_type(rows, data_type, log_scale, filename):
    """
    График "время сортировки от N" для заданного типа данных.
    По одной линии на каждый алгоритм.
    """
    # группируем данные: algorithm -> список (N, time_ms), отсортированный по N
    by_algorithm = defaultdict(list)
    for row in rows:
        if row["data_type"] == data_type:
            by_algorithm[row["algorithm"]].append((row["N"], row["time_ms"]))

    plt.figure(figsize=(9, 6))
    for algorithm, points in sorted(by_algorithm.items()):
        points.sort(key=lambda p: p[0])
        xs = [p[0] for p in points]
        ys = [p[1] for p in points]
        plt.plot(xs, ys, marker="o", label=algorithm)

    plt.xlabel("Размер массива N")
    plt.ylabel("Время сортировки, мс")
    title = f"Время сортировки от N (данные: {data_type})"
    if log_scale:
        plt.xscale("log")
        plt.yscale("log")
        title += ", логарифмическая шкала"
    plt.title(title)
    plt.legend(fontsize=8)
    plt.grid(True, which="both", linestyle="--", alpha=0.4)
    plt.tight_layout()

    path = os.path.join(IMG_DIR, filename)
    plt.savefig(path, dpi=150)
    plt.close()
    print(f"Сохранён график: {path}")


def plot_algorithm_across_data_types(rows, algorithm, filename):
    """
    Для одного алгоритма показываем, как его время сортировки зависит
    от N на разных типах входных данных (random/sorted/reversed/almost_sorted).
    Это хорошо показывает "любимые" и "нелюбимые" случаи алгоритма.
    """
    by_data_type = defaultdict(list)
    for row in rows:
        if row["algorithm"] == algorithm:
            by_data_type[row["data_type"]].append((row["N"], row["time_ms"]))

    if not by_data_type:
        return

    plt.figure(figsize=(9, 6))
    for data_type, points in sorted(by_data_type.items()):
        points.sort(key=lambda p: p[0])
        xs = [p[0] for p in points]
        ys = [p[1] for p in points]
        plt.plot(xs, ys, marker="o", label=data_type)

    plt.xlabel("Размер массива N")
    plt.ylabel("Время сортировки, мс")
    plt.title(f"{algorithm}: время сортировки на разных типах данных")
    plt.legend()
    plt.grid(True, linestyle="--", alpha=0.4)
    plt.tight_layout()

    path = os.path.join(IMG_DIR, filename)
    plt.savefig(path, dpi=150)
    plt.close()
    print(f"Сохранён график: {path}")


def plot_memory_vs_n(rows, data_type, filename):
    """График 'потребление памяти от N' для заданного типа данных."""
    by_algorithm = defaultdict(list)
    for row in rows:
        if row["data_type"] == data_type:
            by_algorithm[row["algorithm"]].append((row["N"], row["memory_kb"]))

    plt.figure(figsize=(9, 6))
    for algorithm, points in sorted(by_algorithm.items()):
        points.sort(key=lambda p: p[0])
        xs = [p[0] for p in points]
        ys = [p[1] for p in points]
        plt.plot(xs, ys, marker="o", label=algorithm)

    plt.xlabel("Размер массива N")
    plt.ylabel("Пиковая память, КБ")
    plt.yscale("log")
    plt.title(f"Потребление памяти от N (данные: {data_type})")
    plt.legend(fontsize=8)
    plt.grid(True, which="both", linestyle="--", alpha=0.4)
    plt.tight_layout()

    path = os.path.join(IMG_DIR, filename)
    plt.savefig(path, dpi=150)
    plt.close()
    print(f"Сохранён график: {path}")


def main():
    os.makedirs(IMG_DIR, exist_ok=True)
    rows = load_results()

    # 1. Время от N для random-данных: обычный и логарифмический масштаб
    plot_time_vs_n_for_data_type(rows, "random", log_scale=False, filename="time_vs_n_random_linear.png")
    plot_time_vs_n_for_data_type(rows, "random", log_scale=True, filename="time_vs_n_random_loglog.png")

    # 2. Для каждого алгоритма - сравнение по типам входных данных
    algorithms = sorted(set(row["algorithm"] for row in rows))
    for algorithm in algorithms:
        filename = f"data_types_{algorithm}.png"
        plot_algorithm_across_data_types(rows, algorithm, filename)

    # 3. Память от N для random-данных
    plot_memory_vs_n(rows, "random", filename="memory_vs_n_random.png")

    print("Все графики построены.")


if __name__ == "__main__":
    main()
