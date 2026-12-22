"""커밋 그래프 탐색 — 명령이나 출력은 모르고, hash -> Commit 표만 받아 hash 목록을 돌려준다."""

from collections import deque


def children_map(commits):
    """커밋마다 자식 hash 목록을 만든다. 커밋에는 부모만 적혀 있어 거꾸로 뒤집는다."""
    children = {commit_hash: [] for commit_hash in commits}
    for commit in commits.values():
        for parent in commit.parents:
            children[parent].append(commit.hash)
    return children


def topological_order(commits):
    """부모가 자식보다 항상 먼저 나오는 순서(Kahn 알고리즘). 커밋 V개, 연결 E개일 때 O(V + E)."""
    # 만든 시각으로 늘어놓으면 시각이 같거나 어긋날 때 뒤집힐 수 있어, 부모 연결을 직접 센다.
    children = children_map(commits)
    waiting = {commit.hash: len(commit.parents) for commit in commits.values()}
    ready = deque(commit_hash for commit_hash, count in waiting.items() if count == 0)
    order = []
    while ready:
        current = ready.popleft()
        order.append(current)
        for child in children[current]:
            waiting[child] -= 1
            if waiting[child] == 0:
                ready.append(child)
    return order
