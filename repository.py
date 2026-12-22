"""커밋을 저장하고 hash로 찾는다. 커밋은 부모만 기억하고, 그 연결이 모여 그래프가 된다."""

from dataclasses import dataclass
from datetime import datetime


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
