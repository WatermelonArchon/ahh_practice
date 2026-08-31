# -*- coding: utf-8 -*-
"""
data_generator.py

Здесь собраны функции, которые создают тестовые массивы (списки)
целых чисел для разных сценариев тестирования:

    - random        - случайные числа в произвольном порядке
    - sorted        - числа уже отсортированы по возрастанию
    - reversed      - числа отсортированы по убыванию (наоборот)
    - almost_sorted - 95% чисел стоят на своих "правильных" местах,
                       а 5% случайно перемешаны

Все числа - целые неотрицательные
"""

import random

# Максимальное значение случайного числа в генерируемых массивах
MAX_VALUE = 1_000_000


def generate_random(n):
    #Список из n случайных целых чисел в диапазоне [0, MAX_VALUE]
    return [random.randint(0, MAX_VALUE) for _ in range(n)]


def generate_sorted(n):
    #Список из n чисел, уже отсортированный по возрастанию
    data = generate_random(n)
    data.sort()
    return data


def generate_reversed(n):
    #Список из n чисел, отсортированный по убыванию (наоборот)
    data = generate_random(n)
    data.sort(reverse=True)
    return data


def generate_almost_sorted(n, shuffle_fraction=0.05):
    """
    Список из n чисел, где почти всё (95%) отсортировано по возрастанию,
    а небольшая часть (5% по умолчанию) - случайно перемешана
    """
    data = generate_sorted(n)

    how_many_to_shuffle = int(n * shuffle_fraction)
    if how_many_to_shuffle < 2:
        # если элементов слишком мало, чтобы что-то перемешать -
        # просто возвращаем как есть (для очень маленьких n, например n=10,
        # 5% - это ноль элементов, тут хотя бы 2 переставим по возможности)
        how_many_to_shuffle = min(2, n)

    # выбираем случайные индексы, которые будем перемешивать
    indexes_to_shuffle = random.sample(range(n), how_many_to_shuffle)

    # берём значения по этим индексам и перемешиваем их порядок,
    # а затем расставляем обратно по тем же индексам
    values = [data[i] for i in indexes_to_shuffle]
    random.shuffle(values)
    for index, value in zip(indexes_to_shuffle, values):
        data[index] = value

    return data


# Словарь "имя типа данных" -> "функция-генератор"
ALL_DATA_TYPES = {
    "random": generate_random,
    "sorted": generate_sorted,
    "reversed": generate_reversed,
    "almost_sorted": generate_almost_sorted,
}


if __name__ == "__main__":
    # дай бог понять, работае ли
    n = 20
    for name, generator in ALL_DATA_TYPES.items():
        data = generator(n)
        print(f"{name:15s}: {data}")
