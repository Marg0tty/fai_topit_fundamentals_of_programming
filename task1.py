"""Задание 1. Протокол итерации"""


def consume(iterable) -> list:
    """Собирает элементы iterable, вручную используя iter() и next()."""
    result = []
    iterator = iter(iterable)
    while True:
        try:
            result.append(next(iterator))
        except StopIteration:
            break
    return result


def my_enumerate(iterable, start=0):
    """Упрощенный аналог enumerate."""
    iterator = iter(iterable)
    index = start
    while True:
        try:
            value = next(iterator)
            yield (index, value)
            index += 1
        except StopIteration:
            return


def my_zip(first, second):
    """Упрощенный аналог zip."""
    iter1 = iter(first)
    iter2 = iter(second)
    while True:
        try:
            val1 = next(iter1)
            val2 = next(iter2)
            yield (val1, val2)
        except StopIteration:
            return


if __name__ == "__main__":
    values = [10, 20, 30]
    iterator = iter(values)

    print("iterator is values:", iterator is values)
    print("iter(iterator) is iterator:", iter(iterator) is iterator)
    print(next(iterator))
    print(next(iterator))
    print(next(iterator))
    # print(next(iterator))  # Вызовет StopIteration, закомментировано для корректной работы скрипта

    print("\n--- consume ---")
    print("list:", consume([1, 2, 3]))
    print("tuple:", consume((4, 5)))
    print("str:", consume("abc"))
    print("range:", consume(range(3)))
    print("exhausted iter:", consume(iterator))  # Пустой список, так как итератор исчерпан

    print("\n--- my_enumerate ---")
    for item in my_enumerate(["a", "b", "c"], 10):
        print(item)
        
    print("\n--- my_zip ---")
    for item in my_zip([1, 2, 3], "abc"):
        print(item)