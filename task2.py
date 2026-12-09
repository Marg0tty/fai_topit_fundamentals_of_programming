"""Задание 2. Собственный итератор"""


class StepRangeIterator:
    def __init__(self, start: int, stop: int, step: int):
        self.current = start
        self.stop = stop
        self.step = step

    def __iter__(self):
        return self

    def __next__(self) -> int:
        if self.step > 0 and self.current >= self.stop:
            raise StopIteration
        if self.step < 0 and self.current <= self.stop:
            raise StopIteration
        
        val = self.current
        self.current += self.step
        return val


class StepRange:
    def __init__(self, start: int, stop: int, step: int):
        if step == 0:
            raise ValueError("Шаг не может быть нулевым")
        self.start = start
        self.stop = stop
        self.step = step

    def __iter__(self) -> StepRangeIterator:
        return StepRangeIterator(self.start, self.stop, self.step)

    def __len__(self) -> int:
        if (self.step > 0 and self.start >= self.stop) or (self.step < 0 and self.start <= self.stop):
            return 0
        # Формула длины арифметической прогрессии
        return abs((self.stop - self.start + (self.step - 1 if self.step > 0 else self.step + 1)) // self.step)

    def __contains__(self, item: int) -> bool:
        if (self.step > 0 and not (self.start <= item < self.stop)) or \
           (self.step < 0 and not (self.start >= item > self.stop)):
            return False
        return (item - self.start) % self.step == 0

    def __repr__(self) -> str:
        return f"StepRange({self.start}, {self.stop}, {self.step})"


if __name__ == "__main__":
    print("0 to 5, step 1:", list(StepRange(0, 5, 1)))
    print("5 to 0, step -1:", list(StepRange(5, 0, -1)))
    print("0 to 0, step 1:", list(StepRange(0, 0, 1)))
    print("0 to 5, step -1:", list(StepRange(0, 5, -1)))

    r = StepRange(2, 11, 3)
    print(f"\nRange: {repr(r)}")
    print(f"Len: {len(r)}")
    print(f"5 in r: {5 in r}")
    print(f"6 in r: {6 in r}")
    
    # Проверка независимости итераторов
    iter1 = iter(r)
    iter2 = iter(r)
    print("\nIndependent iterators:")
    print(next(iter1))
    print(next(iter2))
    print(next(iter1))
    print(next(iter2))