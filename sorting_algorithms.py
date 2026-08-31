"""
Общее правило для всех функций в этом файле:
    - на вход подаётся список (list) целых чисел
    - функция ничего не печатает и не выводит на экран
    - функция возвращает НОВЫЙ отсортированный список по возрастанию
      (даже если внутри мы сортируем "на месте", в конце возвращаем список)

Важно: специально генерируем только неотрицательные числа
"""

import random


# ---------------------------------------------------------------------------
# АЛГОРИТМЫ СО СЛОЖНОСТЬЮ O(n^2)
# ---------------------------------------------------------------------------

def bubble_sort(arr):
    """
    Сортировка пузырьком

    Идея: много раз проходим по массиву и сравниваем соседние элементы.
    Если слева элемент больше, чем справа - меняем их местами.
    С каждым проходом самый большой "непристроенный" элемент
    "всплывает" в конец массива, как пузырёк воздуха в воде
    """
    a = list(arr)  # копируем список, чтобы не портить исходные данные
    n = len(a)

    for i in range(n - 1):
        # флаг, чтобы не делать лишние проходы, если массив уже отсортирован
        swapped = False
        for j in range(n - 1 - i):
            if a[j] > a[j + 1]:
                a[j], a[j + 1] = a[j + 1], a[j]
                swapped = True
        if not swapped:
            break

    return a


def selection_sort(arr):
    """
    Сортировка выбором

    Идея: на каждом шаге ищем в неотсортированной части массива
    самый маленький элемент и ставим его в начало этой части
    """
    a = list(arr)
    n = len(a)

    for i in range(n - 1):
        min_index = i
        for j in range(i + 1, n):
            if a[j] < a[min_index]:
                min_index = j
        if min_index != i:
            a[i], a[min_index] = a[min_index], a[i]

    return a


def insertion_sort(arr):
    """
    Сортировка вставками

    Идея: берём очередной элемент и вставляем его на нужное место
    среди уже отсортированных элементов слева от него
    """
    a = list(arr)

    for i in range(1, len(a)):
        key = a[i]
        j = i - 1
        while j >= 0 and a[j] > key:
            a[j + 1] = a[j]
            j -= 1
        a[j + 1] = key

    return a


# ---------------------------------------------------------------------------
# АЛГОРИТМЫ СО СЛОЖНОСТЬЮ O(n log n)
# ---------------------------------------------------------------------------

def merge_sort(arr):
    """
    Сортировка слиянием (merge sort)

    Идея: "разделяй и властвуй"
    1) Делим массив пополам, пока не останутся кусочки по 1 элементу
       (массив из одного элемента уже "отсортирован")
    2) Затем аккуратно сливаем (merge) пары отсортированных кусочков
       в один отсортированный кусочек побольше
    """
    a = list(arr)

    if len(a) <= 1:
        return a

    middle = len(a) // 2
    left = merge_sort(a[:middle])
    right = merge_sort(a[middle:])

    return _merge_two_sorted_lists(left, right)


def _merge_two_sorted_lists(left, right):
    """Вспомогательная функция: слить два уже отсортированных списка в один"""
    result = []
    i = 0
    j = 0

    while i < len(left) and j < len(right):
        if left[i] <= right[j]:
            result.append(left[i])
            i += 1
        else:
            result.append(right[j])
            j += 1

    # добавляем "хвост", который остался не использован
    result.extend(left[i:])
    result.extend(right[j:])

    return result


def quick_sort(arr):
    """
    Быстрая сортировка (quick sort)

    Идея: выбираем "опорный элемент" (pivot), разбиваем массив на три
    части: элементы меньше pivot, равные pivot и больше pivot
    Затем рекурсивно сортируем "меньше" и "больше" части

    ВАЖНО про реализацию:
    Мы написали её НЕ рекурсивно, чтобы
    избежать ошибки "maximum recursion depth exceeded"

    Также pivot выбирается СЛУЧАЙНО (random.choice) - это защищает нас
    от худшего случая O(n^2), который случается у классического
    quick sort, если всегда брать в качестве pivot первый или последний
    элемент на уже отсортированном или перевёрнутом массиве
    """
    a = list(arr)
    if len(a) <= 1:
        return a

    # стек хранит пары (левая_граница, правая_граница) - индексы включительно
    stack = [(0, len(a) - 1)]

    while stack:
        low, high = stack.pop()
        if low >= high:
            continue

        pivot_index = random.randint(low, high)
        pivot_value = a[pivot_index]

        # переносим pivot в конец, чтобы было удобнее разбивать
        a[pivot_index], a[high] = a[high], a[pivot_index]

        # индекс, куда будем класть элементы меньше pivot
        store_index = low
        for i in range(low, high):
            if a[i] < pivot_value:
                a[i], a[store_index] = a[store_index], a[i]
                store_index += 1

        # ставим pivot на его законное место
        a[store_index], a[high] = a[high], a[store_index]

        # кладём в стек обе половины для дальнейшей сортировки
        stack.append((low, store_index - 1))
        stack.append((store_index + 1, high))

    return a


def heap_sort(arr):
    """
    Пирамидальная сортировка (heap sort)

    Идея:
    1) Строим из массива максимальную кучу - двоичное дерево,
       хранящееся в массиве, где родитель всегда больше своих детишек
       Тогда самый большой элемент всегда лежит в корне (индекс 0)
    2) По очереди забираем корень (максимум) и ставим его в конец массива,
       уменьшая размер кучи, и просеиваем новый корень вниз,
       чтобы восстановить свойство кучи
    """
    a = list(arr)
    n = len(a)

    # шаг 1: строим кучу. Начинаем с последнего "не листового" узла.
    for i in range(n // 2 - 1, -1, -1):
        _sift_down(a, n, i)

    # шаг 2: по одному вынимаем максимум из кучи
    for end in range(n - 1, 0, -1):
        a[0], a[end] = a[end], a[0]   # максимум уходит в конец
        _sift_down(a, end, 0)         # восстанавливаем кучу для оставшихся

    return a


def _sift_down(a, heap_size, root):
    """
    Вспомогательная функция для heap_sort: "просеивание вниз"
    Проверяет, что элемент a[root] больше своих детишек
    Если нет - меняет его местами с самым большим ребёночком
    и продолжает проверку дальше вниз по дереву
    """
    largest = root
    left = 2 * root + 1
    right = 2 * root + 2

    if left < heap_size and a[left] > a[largest]:
        largest = left

    if right < heap_size and a[right] > a[largest]:
        largest = right

    if largest != root:
        a[root], a[largest] = a[largest], a[root]
        _sift_down(a, heap_size, largest)


# ---------------------------------------------------------------------------
# АЛГОРИТМЫ СО СЛОЖНОСТЬЮ O(n)  (работают только с целыми неотриц. числами)
# ---------------------------------------------------------------------------

def counting_sort(arr):
    """
    Сортировка подсчётом (counting sort)

    Идея: НЕ сравниваем элементы друг с другом. Вместо этого создаём
    массив-счётчик размером (максимальное значение + 1) и для каждого
    числа увеличиваем соответствующую ячейку счётчика на 1
    Потом просто проходим по счётчику от 0 до максимума и
    "выписываем" каждое число столько раз, сколько оно встретилось
    """
    a = list(arr)
    if not a:
        return a

    max_value = max(a)
    counts = [0] * (max_value + 1)

    for number in a:
        counts[number] += 1

    result = []
    for value, how_many_times in enumerate(counts):
        result.extend([value] * how_many_times)

    return result


def radix_sort(arr):
    """
    Поразрядная сортировка (radix sort, LSD - Least Significant Digit)

    Идея: сортируем числа не целиком, а разряд за разрядом,
    начиная с единиц, потом десятки, сотни и т.д.
    На каждом разряде используем "устойчивую" сортировку подсчётом
    по цифрам (0..9), устойчивость важна, чтобы порядок,
    достигнутый на предыдущих разрядах, не ломался
    """
    a = list(arr)
    if not a:
        return a

    max_value = max(a)
    digit_place = 1  # 1 - единицы, 10 - десятки, 100 - сотни, ...

    while max_value // digit_place > 0:
        a = _counting_sort_by_digit(a, digit_place)
        digit_place *= 10

    return a


def _counting_sort_by_digit(a, digit_place):
    """
    Вспомогательная функция для radix_sort: устойчивая сортировка
    подсчётом по одному разряду (digit_place = 1, 10, 100, ...)
    """
    n = len(a)
    output = [0] * n
    counts = [0] * 10  # цифры от 0 до 9

    for number in a:
        digit = (number // digit_place) % 10
        counts[digit] += 1

    # превращаем counts в накопленные суммы, чтобы знать, на какую позицию в output ставить каждое число
    for i in range(1, 10):
        counts[i] += counts[i - 1]

    # идём с конца массива
    for i in range(n - 1, -1, -1):
        digit = (a[i] // digit_place) % 10
        counts[digit] -= 1
        output[counts[digit]] = a[i]

    return output


def bucket_sort(arr, bucket_count=10):
    """
    Блочная сортировка (bucket sort)

    Идея: разбиваем диапазон значений на несколько корзин (buckets)
    Раскладываем числа по корзинам в зависимости от их величины,
    затем сортируем каждую корзину отдельно, и в конце
    просто соединяем все корзины по порядку
    """
    a = list(arr)
    if not a:
        return a

    min_value = min(a)
    max_value = max(a)

    # если все числа одинаковые - можно сразу вернуть массив
    if min_value == max_value:
        return a

    buckets = [[] for _ in range(bucket_count)]
    value_range = max_value - min_value + 1

    for number in a:
        # определяем, в какую корзину положить число
        index = (number - min_value) * bucket_count // value_range
        if index == bucket_count:  # защита от выхода за границу
            index -= 1
        buckets[index].append(number)

    result = []
    for bucket in buckets:
        # сортируем каждую корзину простой сортировкой вставками
        sorted_bucket = insertion_sort(bucket)
        result.extend(sorted_bucket)

    return result


# ---------------------------------------------------------------------------
# ВСТРОЕННЫЕ (для сравнения)
# ---------------------------------------------------------------------------

def builtin_sorted(arr):
    """Просто вызываем встроенную функцию sorted() - для сравнения"""
    return sorted(arr)


# Словарь "имя алгоритма" -> "функция"
ALL_ALGORITHMS = {
    "bubble_sort": bubble_sort,
    "selection_sort": selection_sort,
    "insertion_sort": insertion_sort,
    "merge_sort": merge_sort,
    "quick_sort": quick_sort,
    "heap_sort": heap_sort,
    "counting_sort": counting_sort,
    "radix_sort": radix_sort,
    "bucket_sort": bucket_sort,
    "builtin_sorted": builtin_sorted,
}

# Алгоритмы со сложностью O(n^2) 
QUADRATIC_ALGORITHMS = {"bubble_sort", "selection_sort", "insertion_sort"}


if __name__ == "__main__":
    # чекаем, работает ли
    test_data = [5, 2, 9, 1, 5, 6, 0, 3, 7, 4]
    expected = sorted(test_data)

    for name, func in ALL_ALGORITHMS.items():
        result = func(test_data)
        status = "OK" if result == expected else "ОШИБКА!"
        print(f"{name:20s} -> {status}")
