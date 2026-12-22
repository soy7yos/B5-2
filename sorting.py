"""직접 구현한 정렬. key 함수를 바꿔 넘기면 같은 코드로 날짜순도 작성자순도 된다."""


def merge_sort(items, key):
    """key(항목)이 작은 것부터 담은 새 목록. 평균·최악 모두 O(n log n)이고 안정 정렬이다."""
    # 퀵 정렬은 최악이 O(n^2)이고 보통 안정 정렬이 아니라, 동률 순서를 따로 챙겨야 해서 쓰지 않았다.
    if len(items) <= 1:
        return list(items)
    middle = len(items) // 2
    return _merge(merge_sort(items[:middle], key), merge_sort(items[middle:], key), key)


def _merge(left, right, key):
    """정렬된 두 목록의 맨 앞끼리 견줘 하나로 합친다."""
    merged = []
    i = j = 0
    while i < len(left) and j < len(right):
        # 같으면 왼쪽(원래 앞에 있던 것)을 먼저 꺼낸다. 그래서 동률은 만든 순서가 지켜진다.
        if key(right[j]) < key(left[i]):
            merged.append(right[j])
            j += 1
        else:
            merged.append(left[i])
            i += 1
    return merged + left[i:] + right[j:]


def insertion_sort(items, key):
    """앞에서부터 한 장씩 제자리에 끼워 넣은 새 목록. 평균·최악 O(n^2), 안정 정렬. 속도 비교용이다."""
    result = list(items)
    for i in range(1, len(result)):
        item = result[i]
        j = i
        while j > 0 and key(item) < key(result[j - 1]):
            result[j] = result[j - 1]
            j -= 1
        result[j] = item
    return result
