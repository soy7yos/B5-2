# B5-2 — Mini Git

커밋 그래프·브랜치·역색인·정렬을 직접 구현해, `mini-git>` 화면에서 명령으로 움직이는 작은 Git. 그래프 라이브러리와 `sorted()`·`list.sort()`를 쓰지 않고, 커밋·로그·경로·조상·검색 명령이 모두 동작하는 것이 완성 조건이다. (Codyssey AI 올인원 2기 · 2단계 AI 도구학습)

## 실행 방법

Python 3.10 이상, 표준 라이브러리만 쓴다. 설치할 것은 없다.

```bash
git clone https://github.com/soy7yos/B5-2.git
cd B5-2
python3 main.py            # 실행 (종료: exit 또는 quit)
python3 -m unittest -v     # 전체 테스트
python3 benchmark.py       # 정렬 속도 비교 (보너스)
```

Windows에서는 `python3` 대신 `python`을 쓴다. 커밋은 메모리에만 있어서 프로그램을 끄면 사라진다.

### 시연 순서

```text
mini-git> init "Alice"
Initialized repository.
Current branch: main
Current user: Alice
mini-git> branch empty                       <- 커밋이 없을 때 만든 브랜치 (No path 시연용)
Created branch: empty
mini-git> commit "Initial commit"
[main 000001] Initial commit
mini-git> branch feature
Created branch: feature
mini-git> switch feature
Switched to branch: feature
mini-git> commit "Add login feature"
[feature 000002] Add login feature
mini-git> init "Bob"                         <- 다시 실행하면 사용자만 바뀐다
Repository already exists. Commits and branches are kept.
Current branch: feature
Current user: Bob
mini-git> switch main
Switched to branch: main
mini-git> commit "Add payment feature"
[main 000003] Add payment feature
mini-git> switch empty
Switched to branch: empty
mini-git> commit "Separate root"
[empty 000004] Separate root
mini-git> log
commit 000001 (Alice, 2026-12-22 21:40:00)
Initial commit
commit 000004 (Bob, 2026-12-22 21:42:00) [empty]
Separate root
commit 000002 (Alice, 2026-12-22 21:40:30) [feature]
Add login feature
commit 000003 (Bob, 2026-12-22 21:41:30) [main]
Add payment feature
mini-git> path 000002 000003
Path: 000002 -> 000001 -> 000003
mini-git> path 000001 000004
No path
mini-git> ancestors 000003
Ancestors:
- 000001: Initial commit
mini-git> search "login"
Found 1 commit:
- 000002: Add login feature
mini-git> search --author=Bob
Found 2 commits:
- 000003: Add payment feature
- 000004: Separate root
```

## 명령

명령어는 대소문자를 가리지 않는다. 공백이 든 값은 따옴표로 감싼다.

| 명령 | 하는 일 |
| --- | --- |
| `INIT <user_name>` | `main` 브랜치·HEAD·현재 사용자를 정한다. 다시 실행하면 사용자만 바꾼다 |
| `BRANCH <branch_name>` | 현재 커밋을 가리키는 브랜치를 만든다. 옮겨 가지는 않는다 |
| `SWITCH <branch_name>` | HEAD를 그 브랜치로 옮긴다 |
| `COMMIT <message>` | 현재 커밋을 부모로 새 커밋을 만들고 역색인에 올린다 |
| `LOG` | 모든 커밋을 부모가 자식보다 먼저 나오게 출력한다 |
| `LOG --sort-by=date\|author` | 시각순 또는 작성자 이름순으로 출력한다 |
| `PATH <commit1> <commit2>` | 가장 짧은 경로. 없으면 `No path` |
| `ANCESTORS <commit_hash>` | 부모 방향으로 닿는 모든 커밋 |
| `SEARCH <keyword>` | 메시지에 그 낱말이 든 커밋 |
| `SEARCH --author=<name>` | 그 작성자의 커밋 |
| `MERGE <branch_name>` (보너스) | 두 브랜치의 끝 커밋을 부모로 갖는 커밋을 만든다. 합칠 것이 없으면 `Nothing to merge.` |
| `DIFF <file1> <file2>` (보너스) | 두 텍스트 파일을 줄 단위로 비교한다. `-` 삭제, `+` 추가, 표시 없음은 공통. `INIT` 없이도 된다. 예: `diff samples/old.txt samples/new.txt` |

### 에러

| 상황 | 출력 |
| --- | --- |
| 인자 개수·옵션·따옴표가 틀림 | `Invalid args` |
| 없는 명령 | `Unknown command: <name>` |
| 없는 브랜치 | `Unknown branch: <name>` |
| 이미 있는 브랜치 | `Branch already exists: <name>` |
| 없는 커밋 | `Unknown commit: <hash>` |
| `INIT` 전에 다른 명령 | `Not initialized` |
| `DIFF`가 파일을 못 읽음 | `Cannot read file: <path>` |

## 파일 구조

| 파일 | 역할 |
| --- | --- |
| `repository.py` | `CommitStore`는 커밋 저장·조회, `Repository`는 브랜치·HEAD·사용자 |
| `inverted_index.py` | 역색인 `keyword -> hash 목록`, `author -> hash 목록` |
| `graph.py` | 탐색: 위상 정렬, BFS, 조상, 최단 경로 |
| `sorting.py` | 병합 정렬, 속도 비교용 삽입 정렬 |
| `diff.py` | LCS로 두 글의 줄 비교 (보너스) |
| `main.py` | 입력 → 나누기 → 실행 → 출력 |
| `benchmark.py` | 두 정렬의 실행 시간 표 (보너스) |
| `samples/` | `DIFF` 시연용 파일 두 개 |
| `test_*.py` | 파일별 테스트 |

`graph.py`와 `sorting.py`는 명령이나 출력을 모른다. 커밋 표나 목록만 받아 결과를 돌려주므로 따로 테스트할 수 있다. docstring은 "무엇을 받아 무엇을 돌려주는지"를, 주석은 다른 방법이 있었는데 이렇게 고른 이유를 적는다.

## 설계 선택

**hash.** `dict`에 `hash -> Commit`으로 담아 평균 O(1)에 찾는다. hash는 `000001`부터 1씩 느는 6자리 번호다. 커밋을 지우는 명령이 없어 같은 번호가 다시 나올 수 없고, 같은 명령을 치면 늘 같은 hash가 나온다.

**DAG.** 새 커밋은 이미 저장된 커밋만 부모로 삼고, 만든 뒤에는 고칠 수 없다(`frozen` dataclass). 그래서 연결은 늘 과거로만 향하고 고리가 생기지 않는다. 고리가 있으면 누가 먼저인지 정할 수 없어 `LOG` 순서를 만들지 못한다.

**브랜치와 HEAD.** 브랜치는 커밋 hash 하나를 적은 이름표이고, HEAD는 현재 브랜치의 이름이다. `COMMIT`은 현재 브랜치의 hash 한 칸만 새 커밋으로 바꾼다. `LOG`의 `[main]`은 그 브랜치가 지금 가리키는 커밋에 붙는다.

**역색인.** 메시지를 공백으로 나누고 소문자로 바꾼 낱말을 키로 쓴다. 커밋할 때마다 바로 올리므로 직후의 검색에도 나온다. 커밋이 n개일 때 순회 검색은 메시지 n개를 다 읽지만, 역색인은 낱말 칸을 평균 O(1)로 찾고 결과만 꺼낸다. 낱말은 전체가 같아야 하고(`log`로는 `login`이 안 나온다), 여러 낱말을 넣으면 모두 가진 커밋만 나온다. 작성자는 대소문자까지 같아야 한다.

**LOG — 위상 정렬(Kahn).** 커밋마다 아직 안 나온 부모 수를 세고, 0인 커밋부터 꺼내면서 자식의 수를 1씩 줄인다. 시각에 기대지 않으므로 시각이 같거나 어긋나도 부모가 먼저 나온다. 커밋 V개, 연결 E개일 때 O(V + E)다.

**PATH와 ANCESTORS — 같은 BFS.** `bfs_distances`는 다음에 갈 수 있는 커밋을 밖에서 받는다. ANCESTORS는 부모만, PATH는 부모와 자식을 함께 넘긴다. 부모 방향만 보면 갈라진 두 브랜치의 끝이 서로 이어지지 않으므로 PATH는 양방향으로 본다.

**PATH의 사전순.** 도착점에서 모든 커밋까지의 거리를 먼저 잰다. 출발점부터 거리가 1 줄어드는 이웃 가운데 가장 작은 hash로 간다. 앞 칸부터 가장 작은 값을 고르니 이어 쓴 글자도 가장 앞선다. 작은 무작위 그래프 100개에서 모든 경로를 비교한 답과 같은지 테스트한다.

**정렬 — 병합 정렬.** 평균과 최악이 모두 O(n log n)이고 안정 정렬이다. 비교할 값을 꺼내는 `key` 함수만 바꿔 날짜순과 작성자순을 처리한다. 둘 다 오름차순이고, 동률은 만든 순서다. 합칠 때 새 목록이 필요해 메모리를 O(n) 더 쓴다.

**merge.** 현재 브랜치의 끝 커밋을 첫째 부모, 대상 브랜치의 끝 커밋을 둘째 부모로 적는다. 대상이 이미 현재 브랜치의 조상이거나 한쪽에 커밋이 없으면 만들지 않는다. 진짜 Git은 현재 브랜치가 대상의 조상일 때 커밋 없이 이름표만 옮기지만(fast-forward), 여기서는 부모가 둘인 커밋을 늘 만든다. merge가 생기면 최단 경로가 여럿일 수 있어 사전순 규칙이 화면에서 드러난다.

**diff — LCS.** 두 파일에서 순서를 지키며 겹치는 가장 긴 줄 묶음의 길이를 표로 채우고, 그 표를 따라가며 공통·삭제·추가를 가른다. 앞에 한 줄이 끼어도 나머지를 공통으로 알아본다. 두 파일이 m줄, n줄이면 시간과 메모리가 O(m × n)이다.

## 정렬 속도 비교 (보너스)

`benchmark.py`가 병합 정렬과 삽입 정렬을 세 번씩 돌려 가장 짧은 시간을 적는다. Windows 11, Python 3.14.4에서 잰 값이고, 컴퓨터마다 다르다.

| 크기 | 입력 | 병합 (ms) | 삽입 (ms) |
| ---: | --- | ---: | ---: |
| 100 | 무작위 | 0.13 | 0.27 |
| 100 | 이미 정렬됨 | 0.10 | 0.01 |
| 1000 | 무작위 | 1.93 | 26.87 |
| 1000 | 이미 정렬됨 | 1.22 | 0.11 |
| 5000 | 무작위 | 11.34 | 711.11 |
| 5000 | 이미 정렬됨 | 6.81 | 0.54 |

무작위 입력을 1000개에서 5000개로 5배 늘리면 병합은 약 6배, 삽입은 약 26배 걸린다. O(n log n)과 O(n²)의 차이다. 이미 정렬된 입력에서는 삽입이 더 빠르다. 옆 칸과 한 번씩만 견주고 끝나 O(n)이기 때문이다.

## 확장 질문

### 커밋이 10배로 늘면

`LOG`와 `PATH`는 부를 때마다 자식 목록을 새로 만들어 커밋 전체를 훑는다. 먼저 느려질 곳은 여기다. `ANCESTORS`도 부를 때마다 모든 커밋의 부모 표를 만들어 함께 느려지지만, 자식 목록은 만들지 않아 둘보다 덜하다. 커밋할 때 자식 목록도 함께 갱신해 두면 `PATH`는 이 준비를 건너뛴다. 출발점과 도착점에서 동시에 BFS를 하면 훑는 범위도 준다. hash 조회와 역색인에서 낱말 칸을 찾는 시간은 거의 그대로다.

### PATH를 부모 방향만 허용한다면

`graph.py`의 `shortest_path`에서 이웃을 한 방향으로 바꾼다. 거리는 도착점에서 재므로 도착점 쪽에서는 자식 목록을, 출발점에서 따라갈 때는 부모 목록을 쓴다. 그러면 자손에서 조상으로 가는 경로만 남고, 형제 브랜치끼리는 `No path`가 된다.

### 작성자순이면서 부모도 먼저라면

위상 정렬에서 꺼낼 수 있는 커밋(남은 부모 0)이 여럿일 때 먼저 온 것 대신 작성자 이름이 가장 앞선 것을 꺼낸다. 이름순이 완전히 지켜지지는 않고, 부모가 먼저라는 조건 안에서 앞선 이름이 먼저 나온다. 꺼내는 일이 잦으므로 최소 힙을 직접 구현해 쓰면 O((V + E) + V log V)다.

### hash를 난수로 만든다면

실행할 때마다 값이 달라져 테스트에 hash를 적어 둘 수 없고, 같은 문제를 다시 만들어 보기도 어렵다. 시드를 고정하면 다시 재현된다. 이미 쓴 값인지 검사하는 코드도 필요하다. 대신 여러 저장소를 합칠 때는 번호가 겹치는 카운터보다 낫다.

## 검증

`python3 -m unittest -v`로 전체 테스트를 돌린다. 단계별 실행 기록은 `logs/`에 있다.

| 확인한 것 | 테스트 | 로그 |
| --- | --- | --- |
| 커밋 다섯 칸, hash 중복 없음, 부모 연결 | `test_repository.py` | `logs/step_1_repository.txt` |
| 브랜치 전환 뒤 커밋이 그 브랜치에 쌓임 | `test_repository.py` · `test_main.py` | `logs/step_2_branch.txt` |
| 커밋 직후 키워드·작성자 검색 | `test_inverted_index.py` | `logs/step_3_search.txt` |
| 부모가 자식보다 먼저 출력 | `test_graph.py` | `logs/step_4_log.txt` |
| 최단 경로, `No path`, 사전순, 조상 전부 | `test_graph.py` | `logs/step_5_path.txt` |
| 날짜·작성자 정렬, 동률 순서 | `test_sorting.py` | `logs/step_6_sort.txt` |
| 에러 문구, 전체 흐름 | `test_main.py` | `logs/step_7_errors.txt` |
| 부모가 둘인 커밋, 같은 길이 경로 중 사전순 | `test_repository.py` · `test_main.py` | `logs/step_8_merge.txt` |
| 추가·삭제·공통 줄 구분 | `test_diff.py` | `logs/step_9_diff.txt` |
| 두 정렬의 결과와 실행 시간 | `test_sorting.py` | `logs/step_10_benchmark.txt` |
