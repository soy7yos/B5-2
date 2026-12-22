"""병합 정렬과 삽입 정렬의 실행 시간을 입력 크기별로 잰다. 실행: python3 benchmark.py"""

import random
import time

from sorting import insertion_sort, merge_sort

SIZES = (100, 1000, 5000)
REPEAT = 3


def measure(sort, items):
    """같은 정렬을 여러 번 돌려 가장 짧은 시간(밀리초)을 고른다."""
    # 평균을 쓰면 그 순간 컴퓨터가 하던 다른 일까지 섞이므로 가장 짧은 값을 쓴다.
    times = []
    for _ in range(REPEAT):
        start = time.perf_counter()
        sort(items, lambda item: item)
        times.append(time.perf_counter() - start)
    return min(times) * 1000


def main():
    """크기마다 무작위 입력과 이미 정렬된 입력으로 두 정렬을 견준다."""
    rng = random.Random(0)
    print("| size | input | merge (ms) | insertion (ms) |")
    print("| ---: | --- | ---: | ---: |")
    for size in SIZES:
        inputs = {"random": [rng.random() for _ in range(size)], "sorted": list(range(size))}
        for name, items in inputs.items():
            print(f"| {size} | {name} | {measure(merge_sort, items):.2f} | {measure(insertion_sort, items):.2f} |")


if __name__ == "__main__":
    main()
