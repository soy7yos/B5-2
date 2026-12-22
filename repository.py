"""커밋 저장소(CommitStore)와, 브랜치·HEAD·사용자를 관리하는 저장소(Repository)."""

from dataclasses import dataclass
from datetime import datetime

from graph import ancestors
from inverted_index import InvertedIndex


class RepositoryError(Exception):
    """사용자에게 그대로 보여 줄 오류 문구를 담는다."""


@dataclass(frozen=True)
class Commit:
    """커밋 하나. 한번 만들면 고칠 수 없다."""

    # 부모를 나중에 바꿀 수 있으면 고리가 생길 수 있어서, 고칠 수 없는 dataclass와 tuple로 막는다.
    hash: str
    message: str
    author: str
    timestamp: datetime
    parents: tuple


class CommitStore:
    """hash -> Commit 표. 커밋을 만들고 찾는 일만 맡는다."""

    def __init__(self):
        self.commits = {}

    def add(self, message, author, parents=()):
        """새 커밋을 만들어 저장한다. 부모는 이미 저장된 커밋이어야 한다."""
        # 이미 있는 커밋만 부모로 삼으므로 연결은 늘 과거로만 향하고, 고리가 생기지 않는다(DAG).
        for parent in parents:
            self.get(parent)
        # 난수 대신 1씩 느는 번호를 쓴다. 커밋을 지우는 명령이 없어 개수 + 1은 겹칠 수 없고, 시연 결과도 늘 같다.
        commit_hash = f"{len(self.commits) + 1:06d}"
        commit = Commit(commit_hash, message, author, datetime.now(), tuple(parents))
        self.commits[commit_hash] = commit
        return commit

    def get(self, commit_hash):
        """hash로 커밋을 바로 찾는다(평균 O(1)). 없으면 RepositoryError."""
        if commit_hash not in self.commits:
            raise RepositoryError(f"Unknown commit: {commit_hash}")
        return self.commits[commit_hash]


class Repository:
    """브랜치·HEAD·현재 사용자를 관리하고, 커밋은 CommitStore에 맡긴다."""

    def __init__(self):
        self.store = CommitStore()
        self.index = InvertedIndex()
        self.branches = {}  # 브랜치 이름 -> 가리키는 커밋 hash (커밋이 없으면 None)
        self.head = None  # 커밋 hash가 아니라 현재 브랜치 이름
        self.user = None

    def init(self, user_name):
        """저장소를 준비한다. 새로 만들었으면 True, 이미 있어서 사용자만 바꿨으면 False."""
        self.user = user_name
        # 작성자를 바꾸는 명령이 INIT뿐이라, 다시 실행하면 커밋을 지우지 않고 사용자만 바꾼다.
        if self.head is not None:
            return False
        self.branches["main"] = None
        self.head = "main"
        return True

    def head_commit(self):
        """현재 브랜치가 가리키는 커밋 hash. 커밋이 없으면 None."""
        return self.branches[self.head]

    def branch_tip(self, name):
        """브랜치가 가리키는 커밋 hash. 없는 브랜치면 RepositoryError."""
        if name not in self.branches:
            raise RepositoryError(f"Unknown branch: {name}")
        return self.branches[name]

    def create_branch(self, name):
        """현재 커밋을 가리키는 새 브랜치를 만든다. HEAD는 옮기지 않는다."""
        if name in self.branches:
            raise RepositoryError(f"Branch already exists: {name}")
        # 커밋이 없어도 허용한다. 두 브랜치가 각각 첫 커밋을 가지면 서로 이어지지 않은 커밋도 만들 수 있다.
        self.branches[name] = self.head_commit()

    def switch(self, name):
        """HEAD를 지정한 브랜치로 옮긴다."""
        self.branch_tip(name)
        self.head = name

    def commit(self, message):
        """현재 커밋을 부모로 새 커밋을 만들고, 현재 브랜치가 그 커밋을 가리키게 한다."""
        parent = self.head_commit()
        return self._add_commit(message, [] if parent is None else [parent])

    def merge(self, name):
        """현재 브랜치와 name의 끝 커밋을 부모로 둘 다 갖는 커밋을 만든다. 합칠 것이 없으면 None."""
        current, target = self.head_commit(), self.branch_tip(name)
        # 이미 품고 있는 커밋을 또 부모로 적으면 연결만 겹치므로 만들지 않는다. 한쪽이 비어 있어도 부모 둘을 채울 수 없다.
        if current is None or target is None:
            return None
        if target == current or target in ancestors(self.store.commits, current):
            return None
        return self._add_commit(f"Merge {name} into {self.head}", [current, target])

    def _add_commit(self, message, parents):
        """커밋 저장, 역색인 갱신, 브랜치 이동을 한 번에 처리한다."""
        commit = self.store.add(message, self.user, parents)
        # 검색할 때 한꺼번에 만들지 않고 커밋할 때마다 올린다. 그래야 커밋 직후의 검색에도 바로 나온다.
        self.index.add(commit)
        self.branches[self.head] = commit.hash
        return commit
