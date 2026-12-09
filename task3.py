"""Задание 3. Генераторы и ленивый конвейер"""
from collections import deque
import tracemalloc


def read_measurements(lines):
    """Преобразует непустые строки в вещественные числа."""
    for line in lines:
        if line.strip():
            yield float(line)


def filter_range(values, minimum: float, maximum: float):
    """Пропускает только значения из закрытого диапазона."""
    for v in values:
        if minimum <= v <= maximum:
            yield v


def moving_average(values, window_size: int):
    """Выдает скользящее среднее для заданного размера окна."""
    if window_size <= 0:
        raise ValueError("Размер окна должен быть положительным")
    
    window = deque(maxlen=window_size)
    current_sum = 0.0
    
    for v in values:
        if len(window) == window_size:
            current_sum -= window.popleft()
        window.append(v)
        current_sum += v
        yield current_sum / len(window)


def take(n, iterable):
    """Возвращает первые n элементов."""
    for i, item in enumerate(iterable):
        if i >= n:
            return
        yield item


def drop(n, iterable):
    """Пропускает первые n элементов."""
    for i, item in enumerate(iterable):
        if i >= n:
            yield item


def batch(iterable, size):
    """Разбивает итерируемый объект на пакеты."""
    if size <= 0:
        raise ValueError("Размер пакета должен быть положительным")
    current_batch = []
    for item in iterable:
        current_batch.append(item)
        if len(current_batch) == size:
            yield current_batch
            current_batch = []
    if current_batch:
        yield current_batch


def memory_test():
    """Сравнение пиковой памяти ленивого и жадного конвейеров."""
    data = ["10.0"] * 100000
    
    tracemalloc.start()
    lazy_pipe = moving_average(filter_range(read_measurements(data), 5.0, 15.0), 3)
    for _ in lazy_pipe: pass
    _, peak_lazy = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    
    tracemalloc.start()
    eager_pipe = [moving_average(filter_range(read_measurements(data), 5.0, 15.0), 3)] # Создание списков на каждом этапе
    # Реально жадная реализация:
    raw = [float(x) for x in data]
    filtered = [v for v in raw if 5.0 <= v <= 15.0]
    # Имитация moving_average списком
    res = []
    w = []
    s = 0.0
    for v in filtered:
        if len(w) == 3: s -= w.pop(0)
        w.append(v)
        s += v
        res.append(s / len(w))
    _, peak_eager = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    
    print(f"Lazy peak memory: {peak_lazy / 1024:.2f} KB")
    print(f"Eager peak memory: {peak_eager / 1024:.2f} KB")


if __name__ == "__main__":
    raw_lines = ["10.0", "", "12.5", "100.0", "11.5", "13.0", "9.5"]
    
    pipeline = moving_average(
        filter_range(
            read_measurements(raw_lines),
            10.0, 15.0
        ),
        3
    )
    
    print("First two:", next(pipeline), next(pipeline))
    print("Rest:", list(pipeline))
    print("Exhausted generator:", list(pipeline)) # Пустой список, генератор одноразовый
    
    # Comprehensions
    squares = [x**2 for x in range(1, 21) if x % 2 == 0]
    print("\nSquares (list comp):", squares)
    
    lengths = {len(s) for s in ["a", "abc", "", "hello"]}
    print("Lengths (set comp):", lengths)
    
    sq_dict = {x: x**2 for x in range(1, 11)}
    print("Dict comp:", sq_dict)
    
    sum_sq = sum(x**2 for x in range(100))
    print("Sum (gen exp):", sum_sq)
    
    print("\n--- Memory test ---")
    memory_test()