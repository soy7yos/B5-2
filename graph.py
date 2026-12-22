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


def bfs_distances(start, neighbors):
    """start에서 닿는 모든 커밋까지의 칸 수. 가까운 것부터 담긴다. neighbors[hash]는 바로 옆 hash 목록이다."""
    # 갈 수 있는 방향을 밖에서 받으므로, 부모 방향(ANCESTORS)과 양방향(PATH)이 이 함수 하나를 함께 쓴다.
    distances = {start: 0}
    queue = deque([start])
    while queue:
        current = queue.popleft()
        for neighbor in neighbors[current]:
            if neighbor not in distances:
                distances[neighbor] = distances[current] + 1
                queue.append(neighbor)
    return distances


def ancestors(commits, start):
    """start에서 부모 방향으로 닿는 모든 커밋. 가까운 조상부터, 자기 자신은 뺀다."""
    parents = {commit.hash: commit.parents for commit in commits.values()}
    return [commit_hash for commit_hash in bfs_distances(start, parents) if commit_hash != start]


def shortest_path(commits, start, goal):
    """부모 연결을 양방향으로 본 가장 짧은 경로. 여럿이면 사전순으로 가장 앞선 것, 없으면 None."""
    children = children_map(commits)
    neighbors = {commit.hash: list(commit.parents) + children[commit.hash] for commit in commits.values()}
    # 짧은 경로를 전부 모아 비교하면 경로 수가 두 배씩 불어날 수 있다. 도착점까지 남은 칸 수를 먼저 재고,
    # 출발점부터 한 칸 가까워지는 이웃 가운데 가장 작은 hash만 고르면 경로를 하나만 만들어도 된다.
    distances = bfs_distances(goal, neighbors)
    if start not in distances:
        return None
    path = [start]
    while path[-1] != goal:
        current = path[-1]
        closer = [n for n in neighbors[current] if distances[n] == distances[current] - 1]
        path.append(min(closer))
    return path
