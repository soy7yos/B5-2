"""역색인 — 낱말과 작성자마다 커밋 hash 목록을 적어 두고, 커밋을 훑지 않고 찾는다."""


def tokenize(text):
    """글을 공백으로 나누고 소문자로 바꾼 낱말 목록."""
    return text.lower().split()


class InvertedIndex:
    """keyword -> hash 목록, author -> hash 목록. 목록은 커밋을 만든 순서다."""

    def __init__(self):
        self.by_keyword = {}
        self.by_author = {}

    def add(self, commit):
        """새 커밋 하나를 두 표에 올린다."""
        # 메시지에 같은 낱말이 두 번 나와도 hash는 한 번만 적도록 set으로 거른다.
        for word in set(tokenize(commit.message)):
            self.by_keyword.setdefault(word, []).append(commit.hash)
        self.by_author.setdefault(commit.author, []).append(commit.hash)

    def search_keyword(self, keyword):
        """낱말이 모두 들어 있는 커밋 hash 목록. 낱말은 전체가 같아야 한다."""
        # 일부만 같은 낱말까지 찾으려면 표의 낱말을 전부 훑어야 해서, 한 칸만 바로 꺼내는 전체 일치를 쓴다.
        words = tokenize(keyword)
        if not words:
            return []
        found = self.by_keyword.get(words[0], [])
        for word in words[1:]:
            others = set(self.by_keyword.get(word, []))
            found = [commit_hash for commit_hash in found if commit_hash in others]
        return list(found)

    def search_author(self, author):
        """작성자 이름이 똑같은(대소문자 포함) 커밋 hash 목록."""
        return list(self.by_author.get(author, []))
