"""Mini Git CLI — 명령 한 줄을 읽어 나누고, 실행하고, 결과를 출력하는 일을 반복한다."""

import shlex
import sys

from diff import diff_lines
from graph import ancestors, shortest_path, topological_order
from repository import Repository, RepositoryError
from sorting import merge_sort

PROMPT = "mini-git> "

# LOG --sort-by=<이름> -> 비교할 값을 꺼내는 함수
SORT_KEYS = {
    "date": lambda commit: commit.timestamp,
    "author": lambda commit: commit.author,
}


class CommandError(Exception):
    """명령 형식이 틀렸을 때 보여 줄 오류 문구를 담는다."""


def cmd_init(repo, args):
    """INIT <user_name>"""
    created = repo.init(args[0])
    title = "Initialized repository." if created else "Repository already exists. Commits and branches are kept."
    return f"{title}\nCurrent branch: {repo.head}\nCurrent user: {repo.user}"


def cmd_branch(repo, args):
    """BRANCH <branch_name>"""
    repo.create_branch(args[0])
    return f"Created branch: {args[0]}"


def cmd_switch(repo, args):
    """SWITCH <branch_name>"""
    repo.switch(args[0])
    return f"Switched to branch: {args[0]}"


def cmd_commit(repo, args):
    """COMMIT <message>"""
    commit = repo.commit(args[0])
    return f"[{repo.head} {commit.hash}] {commit.message}"


def cmd_merge(repo, args):
    """MERGE <branch_name>"""
    commit = repo.merge(args[0])
    if commit is None:
        return "Nothing to merge."
    return f"[{repo.head} {commit.hash}] {commit.message}\nParents: {', '.join(commit.parents)}"


def format_log(repo, commits):
    """커밋 목록을 LOG 형식으로 만든다."""
    # 커밋에 브랜치 칸을 두지 않고, 브랜치가 지금 가리키는 커밋에만 이름을 붙인다.
    names = {}
    for branch, tip in repo.branches.items():
        names.setdefault(tip, []).append(branch)
    lines = []
    for commit in commits:
        label = f" [{', '.join(names[commit.hash])}]" if commit.hash in names else ""
        lines.append(f"commit {commit.hash} ({commit.author}, {commit.timestamp:%Y-%m-%d %H:%M:%S}){label}")
        lines.append(commit.message)
    return "\n".join(lines) or "No commits."


def cmd_log(repo, args):
    """LOG 또는 LOG --sort-by=date|author"""
    if args:
        option, _, name = args[0].lower().partition("=")
        if option != "--sort-by" or name not in SORT_KEYS:
            raise CommandError("Invalid args")
        return format_log(repo, merge_sort(list(repo.store.commits.values()), SORT_KEYS[name]))
    return format_log(repo, [repo.store.get(commit_hash) for commit_hash in topological_order(repo.store.commits)])


def cmd_path(repo, args):
    """PATH <commit1> <commit2>"""
    start, goal = (repo.store.get(commit_hash).hash for commit_hash in args)
    path = shortest_path(repo.store.commits, start, goal)
    return "No path" if path is None else "Path: " + " -> ".join(path)


def cmd_ancestors(repo, args):
    """ANCESTORS <commit_hash>"""
    start = repo.store.get(args[0])
    hashes = ancestors(repo.store.commits, start.hash)
    if not hashes:
        return "No ancestors."
    return "\n".join(["Ancestors:"] + [f"- {h}: {repo.store.get(h).message}" for h in hashes])


def cmd_search(repo, args):
    """SEARCH <keyword> 또는 SEARCH --author=<name>"""
    option, _, value = args[0].partition("=")
    if option.lower() == "--author" and value.strip():
        hashes = repo.index.search_author(value)
    elif args[0].startswith("--"):
        raise CommandError("Invalid args")
    else:
        hashes = repo.index.search_keyword(args[0])
    if not hashes:
        return "Found 0 commits."
    lines = [f"Found {len(hashes)} commit{'s' if len(hashes) > 1 else ''}:"]
    lines += [f"- {commit_hash}: {repo.store.get(commit_hash).message}" for commit_hash in hashes]
    return "\n".join(lines)


def read_lines(path):
    """텍스트 파일을 줄 목록으로 읽는다."""
    try:
        with open(path, encoding="utf-8") as file:
            return file.read().splitlines()
    except (OSError, ValueError):  # ValueError: UTF-8 텍스트가 아님
        raise CommandError(f"Cannot read file: {path}") from None


def cmd_diff(repo, args):
    """DIFF <file1> <file2>"""
    result = diff_lines(read_lines(args[0]), read_lines(args[1]))
    return "\n".join(f"{mark} {line}" for mark, line in result)


# 명령 이름 -> (실행 함수, 받을 수 있는 인자 개수)
COMMANDS = {
    "INIT": (cmd_init, (1,)),
    "BRANCH": (cmd_branch, (1,)),
    "SWITCH": (cmd_switch, (1,)),
    "COMMIT": (cmd_commit, (1,)),
    "MERGE": (cmd_merge, (1,)),
    "LOG": (cmd_log, (0, 1)),
    "PATH": (cmd_path, (2,)),
    "ANCESTORS": (cmd_ancestors, (1,)),
    "SEARCH": (cmd_search, (1,)),
    "DIFF": (cmd_diff, (2,)),
}


def split_words(line):
    """입력 한 줄을 낱말로 나눈다. 따옴표로 감싼 공백은 나누지 않는다."""
    lexer = shlex.shlex(line, posix=True)
    lexer.whitespace_split = True
    # shlex.split은 '\'를 지운다. 메시지와 Windows 경로에 쓴 '\'가 그대로 남도록 특수 문자에서 뺀다.
    lexer.escape = ""
    lexer.commenters = ""
    try:
        return list(lexer)
    except ValueError:  # 따옴표를 닫지 않음
        raise CommandError("Invalid args") from None


def execute(repo, line):
    """명령 한 줄을 실행하고 화면에 낼 문자열을 돌려준다. 오류도 문자열로 돌려준다."""
    try:
        words = split_words(line)
        if not words:
            return ""
        name, args = words[0], words[1:]
        if name.upper() not in COMMANDS:
            raise CommandError(f"Unknown command: {name}")
        function, arg_counts = COMMANDS[name.upper()]
        if len(args) not in arg_counts or not all(arg.strip() for arg in args):
            raise CommandError("Invalid args")
        if repo.head is None and function not in (cmd_init, cmd_diff):
            raise CommandError("Not initialized")
        return function(repo, args)
    except (CommandError, RepositoryError) as error:
        return str(error)


def main():
    """exit나 quit을 칠 때까지 입력 -> 실행 -> 출력을 반복한다."""
    # 화면이나 입력이 처리하지 못하는 글자가 있어도 멈추지 않고 대체 글자로 바꾼다.
    sys.stdin.reconfigure(errors="replace")
    sys.stdout.reconfigure(errors="replace")
    repo = Repository()
    while True:
        try:
            line = input(PROMPT)
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if not sys.stdin.isatty():
            print(line)  # 파일로 넣은 명령은 화면에 안 보이므로 대신 찍는다
        if line.strip().lower() in ("exit", "quit"):
            break
        output = execute(repo, line)
        if output:
            print(output)


if __name__ == "__main__":
    main()
