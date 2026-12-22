"""두 글을 줄 단위로 견준다. 공통 줄은 LCS(순서를 지키며 겹치는 가장 긴 줄 묶음)로 찾는다."""


def diff_lines(old, new):
    """(표시, 줄) 목록을 돌려준다. ' '는 공통, '-'는 old에만, '+'는 new에만 있는 줄이다."""
    # 같은 줄 번호끼리만 견주면 앞에 한 줄만 끼어도 뒤가 전부 바뀐 것으로 나와서 LCS를 쓴다.
    lengths = lcs_lengths(old, new)
    result = []
    i = j = 0
    while i < len(old) and j < len(new):
        if old[i] == new[j]:
            result.append((" ", old[i]))
            i += 1
            j += 1
        elif lengths[i + 1][j] >= lengths[i][j + 1]:  # old의 줄을 버려도 겹치는 길이가 줄지 않는다
            result.append(("-", old[i]))
            i += 1
        else:
            result.append(("+", new[j]))
            j += 1
    result += [("-", line) for line in old[i:]]
    result += [("+", line) for line in new[j:]]
    return result


def lcs_lengths(old, new):
    """lengths[i][j] = old[i:]와 new[j:]에서 순서를 지키며 겹치는 줄의 최대 개수."""
    # shortcut: 표가 두 파일 줄 수의 곱만큼 커진다. 수만 줄짜리를 견주려면 메모리를 덜 쓰는 방법(Myers)으로 바꾼다.
    lengths = [[0] * (len(new) + 1) for _ in range(len(old) + 1)]
    for i in range(len(old) - 1, -1, -1):
        for j in range(len(new) - 1, -1, -1):
            if old[i] == new[j]:
                lengths[i][j] = lengths[i + 1][j + 1] + 1
            else:
                lengths[i][j] = max(lengths[i + 1][j], lengths[i][j + 1])
    return lengths
