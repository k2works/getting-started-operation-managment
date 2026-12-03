---
type: Article
title: "第 14 章: グラフと PERT"
description: "作業の順序をアローダイアグラムで表し、graphlib で結合点を順に並べて、最早・最遅結合点時刻、余裕、クリティカルパスを求める。CPM で費用をかけて期間を縮める手順も作る。"
tags: [article,operation-management-programming,python]
status: draft
generated: { by: claude-code, at: 2026-12-03T00:00:00Z }
---

# 第 14 章: グラフと PERT

## 14.1 この章の地図

ここから第 4 部です。工場の計画を、手順を持ったアルゴリズムとして書きます。この章では、いくつもの作業からなる仕事（工事、新製品の立ち上げ、設備の入れ替えなど）の日程を、**PERT**（Program Evaluation and Review Technique）で計算します。作業の「この作業が終わらないと、次を始められない」というつながりは、**グラフ**（点と矢線の図）で表せます。グラフの点を順に並べるのに、標準ライブラリの **`graphlib`** を使います。

![時間の目盛りに合わせたアローダイアグラム](images/ch14-network.png)

図は、7 つの作業（うち 1 つはダミー）からなる計画の **アローダイアグラム** です。丸が **結合点**、矢線が作業で、結合点は、そこに入る作業がすべて終わる最も早い日（**最早結合点時刻**）の位置に置いています。赤い矢線が、1 日でも遅れると全体が遅れる作業の列（**クリティカルパス**）で、この計画では B-D-E の 10 日です。

| 項目 | 内容 |
| :--- | :--- |
| 運営管理の題材 | 日程計画、PERT（アローダイアグラム、ダミー、最早・最遅結合点時刻、余裕、クリティカルパス）、CPM（費用をかけた期間の短縮） |
| 新しく使う Python | `graphlib`（`TopologicalSorter`）、辞書の結合（`|`） |
| あわせて出てくる | `dataclasses.replace`、`max` と `min` の `default`、`itertools.combinations`、`sorted` の `key`（紹介のみ。第 15 章で詳しく扱う） |
| ファイル | 実装: `lib/chapter14/pert.py`、`lib/chapter14/crash.py`、`lib/chapter14/plot.py`（図）／テスト: `test/chapter14/`（自分で書くときは `practice/chapter14/`） |
| 前提 | [第 6 章](06-modules-and-mrp.md) のデータクラスと、部品表の親と子のつながり |

### 式とコードの対応

| 運営管理の式・手順 | コードの名前 |
| :--- | :--- |
| 作業 = 始まりの結合点 → 終わりの結合点、所要時間 | `Activity` |
| 最早結合点時刻 = 入ってくる作業の（始まりの最早結合点時刻 + 所要時間）の最大 | `earliest_times` |
| 最遅結合点時刻 = 出ていく作業の（終わりの最遅結合点時刻 − 所要時間）の最小 | `latest_times` |
| 余裕 = 終わりの最遅結合点時刻 − 始まりの最早結合点時刻 − 所要時間 | `total_floats` |
| クリティカルパス = 余裕が 0 の作業の列 | `critical_path` |
| CPM: クリティカルパスの上で、1 日あたりの費用が最も安い作業から縮める | `crash_schedule` |

## 14.2 予想する

紙で答えてから、先へ進みます。

1. 作業 A（結合点 1 → 2、4 日）、B（1 → 3、2 日）、C（2 → 3、3 日）の計画で、結合点 3 の最早結合点時刻は何日ですか
2. 同じ計画で、余裕のある作業はどれで、余裕は何日ですか
3. 図の計画（全体 10 日）で、クリティカルパスにない作業 C を 1 日縮めると、全体は何日になりますか

## 14.3 PERT の考え方

### アローダイアグラムとダミー

**アローダイアグラム** では、作業を矢線で、作業の区切りを **結合点**（丸に番号）で表します。矢線の向きが作業の順序で、ある結合点から出る作業は、その結合点に入る作業がすべて終わるまで始められません。

図の計画の作業は、次のとおりです。

| 作業 | 結合点 | 所要時間 | 意味 |
| :--- | :--- | ---: | :--- |
| A | 1 → 2 | 3 日 | 最初に始められる |
| B | 1 → 3 | 5 日 | 最初に始められる |
| C | 2 → 4 | 4 日 | A の後 |
| D | 3 → 4 | 3 日 | A と B の両方の後 |
| E | 4 → 5 | 2 日 | C と D の後 |
| F | 3 → 5 | 4 日 | A と B の両方の後 |
| ダミー | 2 → 3 | 0 日 | 「A が終わるまで D と F を始めない」という順序だけを表す |

D と F は、B だけでなく A の後にも始めたい作業です。A の終わり（結合点 2）から D と F の始まり（結合点 3）へ、時間を持たない矢線を引きます。これが **ダミー** で、図では破線にしています。ダミーは、作業ではなく、順序だけを伝えます。

### 最早と最遅、余裕

日程は、2 回の計算で求めます。

1. **前から**（フォワード）: 最初の結合点を 0 日とし、矢線の向きに、各結合点の **最早結合点時刻**（そこから出る作業を最も早く始められる日）を求めます。入ってくる作業が何本もあれば、最も遅く終わるものに合わせます（最大）。最後の結合点の最早結合点時刻が、全体の所要時間です
2. **後ろから**（バックワード）: 最後の結合点の **最遅結合点時刻**（全体を遅らせずに、そこに入る作業が終わっていればよい最も遅い日）を全体の所要時間とし、矢線と逆向きに求めます。出ていく作業が何本もあれば、最も早く始めなければならないものに合わせます（最小）

作業の **余裕**（全余裕）は、その作業がどれだけ遅れても全体を遅らせないかです。終わりの結合点の最遅結合点時刻から、始まりの結合点の最早結合点時刻と所要時間を引きます。余裕が 0 の作業をつないだ列が **クリティカルパス** で、そこにある作業の遅れは、そのまま全体の遅れになります。日程の管理では、クリティカルパスの作業を重点的に見張ります。

作業の所要時間が見積もりにくいときは、楽観値 $a$・最可能値 $m$・悲観値 $b$ の 3 つを見積もり、$(a + 4m + b) / 6$ を所要時間にする方法もあります（3 点見積もり）。この章では、所要時間は決まった日数とします。

### CPM: 費用をかけて期間を縮める

人や機械を足せば、作業を縮められることがあります。縮めるには費用がかかり、1 日縮めるのにかかる費用（**費用勾配**）は作業ごとに違います。**CPM**（Critical Path Method）では、全体を 1 日縮めるために、次の手順を繰り返します。

1. クリティカルパスの上で、まだ縮められる作業を選ぶ（クリティカルパスにない作業を縮めても、全体は縮まない）
2. 全体が 1 日短くなる作業の組のうち、費用勾配の合計が最も小さい組を 1 日縮める。クリティカルパスが何本もあるときは、すべてのクリティカルパスを 1 日ずつ縮める組が必要になる
3. 目標の日数になるまで、1 と 2 を繰り返す

この章の例の、作業ごとの縮められる限界と費用勾配は、次のとおりです（ダミーは縮めません）。

| 作業 | A | B | C | D | E | F |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| 最短の所要時間（日） | 2 | 3 | 3 | 2 | 1 | 3 |
| 費用勾配（円／日） | 30 | 50 | 25 | 40 | 60 | 10 |

## 14.4 プログラミング

### graphlib で順に並べる

```text
>>> from graphlib import TopologicalSorter
>>> graph = {"cook": {"wash", "cut"}, "cut": {"wash"}, "wash": set()}
>>> list(TopologicalSorter(graph).static_order())
['wash', 'cut', 'cook']
>>> list(TopologicalSorter({"a": {"b"}, "b": {"a"}}).static_order())
Traceback (most recent call last):
  ...
graphlib.CycleError: ('nodes are in a cycle', ['a', 'b', 'a'])
>>> max([], default=0)
0
```

- `TopologicalSorter(グラフ)` のグラフは、「点 → その点より前に来なければならない点の集合」の辞書です。`static_order()` は、前に来る点が必ず先になる並び（**トポロジカル順序**）を返します
- 輪（a の前に b、b の前に a）があると、並べられないので `CycleError` になります。`CycleError` は `ValueError` の一種です
- `max(並び, default=値)` は、並びが空のときに `default` を返します。入ってくる作業のない最初の結合点は、0 日になります

### Red と Green: 作業

`practice/chapter14/` を作り、`practice/chapter14/test_pert.py` にテストを書きます。図の計画を、テストの定数にします。

<!-- replay: imports practice/chapter14/test_pert.py -->
```python
import pytest

from practice.chapter14.pert import Activity

PROJECT = {
    "A": Activity(1, 2, 3),
    "B": Activity(1, 3, 5),
    "C": Activity(2, 4, 4),
    "D": Activity(3, 4, 3),
    "E": Activity(4, 5, 2),
    "F": Activity(3, 5, 4),
    "dummy": Activity(2, 3, 0),
}
```

<!-- replay: add practice/chapter14/test_pert.py -->
```python
def test_作業は始まりと終わりの結合点と所要時間() -> None:
    activity = Activity(1, 2, 3)
    assert (activity.start, activity.end, activity.duration) == (1, 2, 3)


@pytest.mark.parametrize(
    ("start", "end", "duration", "message"),
    [(1, 2, -1, "所要時間"), (2, 2, 3, "結合点")],
)
def test_おかしな作業は作れない(
    start: int, end: int, duration: int, message: str
) -> None:
    with pytest.raises(ValueError, match=message):
        Activity(start, end, duration)
```

<!-- replay: run -->
```text
ModuleNotFoundError: No module named 'practice.chapter14.pert'
```

`practice/chapter14/pert.py` に、第 6 章の部品表の行と同じ形のデータクラスを書きます。ダミーのために、所要時間 0 は許します。

<!-- replay: set practice/chapter14/pert.py -->
```python
"""PERT。アローダイアグラムの結合点時刻、余裕、クリティカルパス。"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Activity:
    """作業。結合点 start から end へ向かう矢線で、duration 日かかる。"""

    start: int
    end: int
    duration: int

    def __post_init__(self) -> None:
        if self.duration < 0:
            raise ValueError("所要時間は 0 以上でなければならない")
        if self.start == self.end:
            raise ValueError("始まりと終わりの結合点が同じ作業は作れない")
```

<!-- replay: run -->
```text
3 passed
```

### 最早と最遅の結合点時刻

<!-- replay: imports practice/chapter14/test_pert.py -->
```python
from dataclasses import replace

import pytest

from practice.chapter14.pert import (
    Activity,
    earliest_times,
    latest_times,
    project_duration,
)
```

<!-- replay: add practice/chapter14/test_pert.py -->
```python
def test_最早結合点時刻は前の作業の終わりの最大() -> None:
    # 結合点 3 は、B の 5 日と、A からダミーを通る 3 日の遅いほう
    assert earliest_times(PROJECT) == {1: 0, 2: 3, 3: 5, 4: 8, 5: 10}


def test_ダミーは時間を持たずに順序だけを伝える() -> None:
    longer_a = PROJECT | {"A": replace(PROJECT["A"], duration=6)}
    assert earliest_times(longer_a)[3] == 6


def test_最遅結合点時刻は後の作業の始まりの最小() -> None:
    assert latest_times(PROJECT) == {1: 0, 2: 4, 3: 5, 4: 8, 5: 10}
```

- `PROJECT | {"A": …}` は、2 つの辞書を結合した新しい辞書です。同じキーは右側の値になるので、A だけを差し替えた計画になります。`PROJECT` は変わりません
- `replace(作業, duration=6)` は、データクラスの一部の値だけを変えた新しい値を作ります（第 6 章のデータクラスは書き換えられないので、こうして作り直します）
- A を 6 日にすると、ダミーを通って、結合点 3 は B の 5 日ではなく A の 6 日を待ちます

<!-- replay: run -->
```text
ImportError: cannot import name 'earliest_times'
```

<!-- replay: imports practice/chapter14/pert.py -->
```python
"""PERT。アローダイアグラムの結合点時刻、余裕、クリティカルパス。"""

from dataclasses import dataclass
from graphlib import TopologicalSorter
```

<!-- replay: add practice/chapter14/pert.py -->
```python
def _node_order(activities: dict[str, Activity]) -> list[int]:
    """結合点を、前の作業がすべて先に来る順に並べる。輪があればエラー。"""
    graph: dict[int, set[int]] = {}
    for activity in activities.values():
        graph.setdefault(activity.start, set())
        graph.setdefault(activity.end, set()).add(activity.start)
    return list(TopologicalSorter(graph).static_order())


def earliest_times(activities: dict[str, Activity]) -> dict[int, int]:
    """最早結合点時刻。結合点に入る作業の、最早の終わりの最大。"""
    times: dict[int, int] = {}
    for node in _node_order(activities):
        times[node] = max(
            (times[a.start] + a.duration for a in activities.values() if a.end == node),
            default=0,
        )
    return times


def latest_times(activities: dict[str, Activity]) -> dict[int, int]:
    """最遅結合点時刻。結合点から出る作業の、最遅の始まりの最小。"""
    finish = project_duration(activities)
    times: dict[int, int] = {}
    for node in reversed(_node_order(activities)):
        times[node] = min(
            (times[a.end] - a.duration for a in activities.values() if a.start == node),
            default=finish,
        )
    return dict(sorted(times.items()))


def project_duration(activities: dict[str, Activity]) -> int:
    """全体の所要時間。最早結合点時刻の最大。"""
    return max(earliest_times(activities).values())
```

- `_node_order` は、作業の矢線から「結合点 → その前の結合点の集合」のグラフを作ります。`setdefault(キー, 値)` は、キーがなければ値を入れてから、そのキーの値を返します。最初の結合点も、前の結合点のない点としてグラフに入れます
- `earliest_times` は、トポロジカル順序で結合点を見るので、入ってくる作業の始まりの時刻は、いつも先に求まっています。`latest_times` は、同じ並びを `reversed` で後ろから見ます
- 出ていく作業のない最後の結合点は、`default` の全体の所要時間になります

<!-- replay: run -->
```text
6 passed
```

### 余裕とクリティカルパス

<!-- replay: imports practice/chapter14/test_pert.py -->
```python
from dataclasses import replace

import pytest

from practice.chapter14.pert import (
    Activity,
    critical_path,
    earliest_times,
    latest_times,
    project_duration,
    total_floats,
)
```

<!-- replay: add practice/chapter14/test_pert.py -->
```python
def test_余裕は最遅の終わりから最早の始まりと所要時間を引く() -> None:
    assert total_floats(PROJECT) == {
        "A": 1,
        "B": 0,
        "C": 1,
        "D": 0,
        "E": 0,
        "F": 1,
        "dummy": 2,
    }


def test_クリティカルパスは余裕0の作業を始まりの順に並べる() -> None:
    assert critical_path(PROJECT) == ["B", "D", "E"]
    assert project_duration(PROJECT) == 10


def test_クリティカルパスが2本になることがある() -> None:
    longer_c = PROJECT | {"C": replace(PROJECT["C"], duration=5)}
    assert critical_path(longer_c) == ["A", "B", "C", "D", "E"]


def test_作業の順序が輪になっていたら計算しない() -> None:
    loop = PROJECT | {"back": Activity(4, 2, 1)}
    with pytest.raises(ValueError, match="cycle"):
        earliest_times(loop)
```

- C を 5 日にすると、A-C-E も 10 日になり、A と C の余裕も 0 になります
- 輪のある計画は、`graphlib` の `CycleError`（`ValueError` の一種）で止まります。エラーの文は英語なので、`match` は `"cycle"` にします

<!-- replay: run -->
```text
ImportError: cannot import name 'critical_path'
```

<!-- replay: add practice/chapter14/pert.py -->
```python
def total_floats(activities: dict[str, Activity]) -> dict[str, int]:
    """作業ごとの余裕 = 終わりの最遅結合点時刻 − 始まりの最早結合点時刻 − 所要時間。"""
    earliest = earliest_times(activities)
    latest = latest_times(activities)
    return {
        name: latest[a.end] - earliest[a.start] - a.duration
        for name, a in activities.items()
    }


def critical_path(activities: dict[str, Activity]) -> list[str]:
    """余裕が 0 の作業（ダミーを除く）を、始まりの早い順、名前の順に並べる。"""
    earliest = earliest_times(activities)
    floats = total_floats(activities)
    critical = [
        name for name, a in activities.items() if floats[name] == 0 and a.duration > 0
    ]
    return sorted(critical, key=lambda name: (earliest[activities[name].start], name))
```

- ダミーは、余裕が 0 でも作業ではないので、クリティカルパスの作業の列から外します
- `sorted(並び, key=関数)` は、関数の値の順に並べ替えます。ここでは「始まりの最早結合点時刻、名前」の組の順です。`key` は第 15 章で詳しく扱います

<!-- replay: run -->
```text
10 passed
```

### CPM

`practice/chapter14/test_crash.py` にテストを書きます。

<!-- replay: imports practice/chapter14/test_crash.py -->
```python
import pytest

from practice.chapter14.crash import Crash, crash_schedule
from practice.chapter14.pert import Activity, project_duration

PROJECT = {
    "A": Activity(1, 2, 3),
    "B": Activity(1, 3, 5),
    "C": Activity(2, 4, 4),
    "D": Activity(3, 4, 3),
    "E": Activity(4, 5, 2),
    "F": Activity(3, 5, 4),
    "dummy": Activity(2, 3, 0),
}
CRASHES = {
    "A": Crash(2, 30),
    "B": Crash(3, 50),
    "C": Crash(3, 25),
    "D": Crash(2, 40),
    "E": Crash(1, 60),
    "F": Crash(3, 10),
}
```

<!-- replay: add practice/chapter14/test_crash.py -->
```python
def test_1日短くするにはクリティカルパスの費用の安い作業を縮める() -> None:
    shortened, cost = crash_schedule(PROJECT, CRASHES, target=9)
    assert project_duration(shortened) == 9
    assert shortened["D"].duration == 2
    assert cost == 40


def test_クリティカルパスが何本もあれば全部を縮める組の安いほうを選ぶ() -> None:
    # 9 日の時点で、B-D-E、A-C-E、B-F の 3 本がクリティカルパス
    shortened, cost = crash_schedule(PROJECT, CRASHES, target=8)
    assert project_duration(shortened) == 8
    durations = {name: shortened[name].duration for name in ["D", "E", "F"]}
    assert durations == {"D": 2, "E": 1, "F": 3}
    assert cost == 40 + 60 + 10


def test_目標がすでに満たされていれば縮めない() -> None:
    shortened, cost = crash_schedule(PROJECT, CRASHES, target=10)
    assert shortened == PROJECT
    assert cost == 0


def test_縮められる限界を超える目標は計算しない() -> None:
    with pytest.raises(ValueError, match="短くできない"):
        crash_schedule(PROJECT, CRASHES, target=5)


def test_最短の所要時間と費用は0以上() -> None:
    with pytest.raises(ValueError, match="最短"):
        Crash(-1, 10)
    with pytest.raises(ValueError, match="費用"):
        Crash(1, -10)
```

- 10 日から 9 日へは、クリティカルパス B-D-E のうち、費用勾配の最も安い D（40 円）を縮めます
- 9 日の時点で、B-D-E、A-C-E、B-F の 3 本がクリティカルパスになります。D はもう縮められないので、3 本をすべて縮める組を探します。E と F（60 + 10 = 70 円）が、B と C（50 + 25 = 75 円）より安くなります

<!-- replay: run -->
```text
ModuleNotFoundError: No module named 'practice.chapter14.crash'
```

<!-- replay: set practice/chapter14/crash.py -->
```python
"""CPM。費用をかけて作業を縮め、全体の所要時間を短くする。"""

from dataclasses import dataclass, replace
from itertools import combinations

from practice.chapter14.pert import Activity, critical_path, project_duration


@dataclass(frozen=True)
class Crash:
    """作業を縮められる限界（最短の所要時間）と、1 日縮めるのにかかる費用。"""

    min_duration: int
    cost_per_day: int

    def __post_init__(self) -> None:
        if self.min_duration < 0:
            raise ValueError("最短の所要時間は 0 以上でなければならない")
        if self.cost_per_day < 0:
            raise ValueError("1 日あたりの費用は 0 以上でなければならない")


def _shorten(
    activities: dict[str, Activity], names: tuple[str, ...]
) -> dict[str, Activity]:
    """names の作業を、それぞれ 1 日ずつ縮めた計画を返す。"""
    return activities | {
        name: replace(activities[name], duration=activities[name].duration - 1)
        for name in names
    }


def crash_schedule(
    activities: dict[str, Activity], crashes: dict[str, Crash], target: int
) -> tuple[dict[str, Activity], int]:
    """全体の所要時間が target 日になるまで、1 日ずつ最も安く縮める。

    1 日ごとに、まだ縮められるクリティカルパスの作業の組のうち、全体が 1 日
    短くなる組で、費用の合計が最も小さいものを縮める。縮めた計画と費用を返す。
    """
    plan, total = activities, 0
    while project_duration(plan) > target:
        candidates = [
            name
            for name in critical_path(plan)
            if name in crashes and plan[name].duration > crashes[name].min_duration
        ]
        best: tuple[int, dict[str, Activity]] | None = None
        for size in range(1, len(candidates) + 1):
            for names in combinations(candidates, size):
                trial = _shorten(plan, names)
                cost = sum(crashes[name].cost_per_day for name in names)
                shorter = project_duration(trial) < project_duration(plan)
                if shorter and (best is None or cost < best[0]):
                    best = (cost, trial)
        if best is None:
            raise ValueError(f"{target} 日までは短くできない")
        total += best[0]
        plan = best[1]
    return plan, total
```

- `combinations(並び, 個数)` は、並びから個数ぶんを選ぶ組（順序を区別しない）を、すべて返します。第 12 章の `permutations` と違い、`("B", "D")` と `("D", "B")` は 1 つと数えます
- 縮める組の候補は、1 個から全部まで、すべて試します。作業の数が多いと組の数が急に増えますが、この章の大きさなら一瞬です
- 縮める作業がなくなっても目標に届かなければ、エラーにします

<!-- replay: run -->
```text
15 passed
```

### 図

`lib/chapter14/plot.py` の `plot_network(c_duration)` は、例の計画（定数 `EXAMPLE`）の作業 C の所要時間を差し替えて、アローダイアグラムを描きます。

- 結合点は、横を最早結合点時刻、縦を定数 `NODE_ROWS` の高さにして、`scatter` で打ちます
- 矢線は `ax.annotate("", xy=終わり, xytext=始まり, arrowprops=…)` で引きます。`arrowprops` で、矢じりの形・色・線の種類を決めます。クリティカルパスは赤、ダミーは破線です

図のテスト（`test/chapter14/test_plot.py`）は、結合点の横の位置、矢線の数と赤い矢線の数、ダミーの破線、題名の所要時間とクリティカルパスを確かめます。

### Refactor

結合点の並びは `_node_order` の 1 か所で求め、前からと後ろからの計算で使い回しています。CPM は、クリティカルパスと所要時間の計算を `pert.py` に任せ、縮める組を選ぶことだけを書いています。完成形は `lib/chapter14/` で、完成形のテストには、自分で書いたものに、境界の値のテスト（変更できない作業、余裕のないダミー、並んだ経路を一緒に縮める場合、費用が同じ場合）と、図のテストを足しています。

```bash
uv run pytest test/chapter14
```

```text
27 passed
```

### 予想の答え合わせ

次の内容を `practice/chapter14/answer.py` に保存して、`uv run python -m practice.chapter14.answer` で実行します。

```python
from lib.chapter14.pert import Activity, earliest_times, project_duration, total_floats
from lib.chapter14.plot import EXAMPLE

small = {"A": Activity(1, 2, 4), "B": Activity(1, 3, 2), "C": Activity(2, 3, 3)}
print(earliest_times(small)[3], total_floats(small)["B"])
print(project_duration(EXAMPLE), project_duration(EXAMPLE | {"C": Activity(2, 4, 3)}))
```

```text
7 5
10 10
```

- 1 つ目の問い: 結合点 3 に入るのは、B（0 + 2 = 2 日）と C（4 + 3 = 7 日）です。遅いほうの **7 日** です
- 2 つ目の問い: **B** に **5 日** の余裕があります（7 − 0 − 2）。A と C はクリティカルパスです
- 3 つ目の問い: **10 日のまま** です。C には 1 日の余裕があり、縮めても余裕が増えるだけです

### ノートブックで試す

`notebooks/ch14_graph_and_pert.ipynb` を開き（起動は `uv run jupyter lab --notebook-dir notebooks`）、Run All Cells で実行します。作業 C の所要時間をスライダーで動かします。初期値（4 日）では、全体は 10 日で、クリティカルパスは B-D-E です。5 日にすると A-C-E も 10 日になり、6 日以上では A-C-E だけがクリティカルパスになって、全体が延びます。

## 14.5 規則で言うと

1. **順序のあるものは、グラフにして、前に来るものから順に計算する**
2. **全体を決めるのは、最も長い経路だけ。** 縮めるなら、その経路の上で縮める
3. **前からと後ろからの 2 回の計算の差が、ゆとりになる**

| 混同しやすい点 | 違い（コードで言うと） |
| :--- | :--- |
| 最早結合点時刻と最遅結合点時刻 | `earliest_times` は入ってくる作業の最大（前から）、`latest_times` は出ていく作業の最小（後ろから）です |
| 余裕と所要時間 | `total_floats` は、終わりの最遅から始まりの最早を引き、さらに所要時間を引きます。所要時間を引き忘れると、作業ができる期間の長さになります |
| 作業とダミー | ダミーは `duration=0` の `Activity` です。順序は伝えますが、`critical_path` には入れません |
| `permutations` と `combinations` | `permutations` は並べる順序を区別し（第 12 章の向きのある組）、`combinations` は区別しません（縮める作業の組） |
| PERT と CPM | PERT は日程と余裕を求め、CPM は費用をかけて日程を縮めます。CPM は PERT の結果（クリティカルパス）を使います |

**このモデルが成り立たない場面**: 所要時間を決まった日数としています。実際には作業はばらつくので、クリティカルパスでない経路が、遅れによって新しいクリティカルパスになることがあります。人や機械の数の制約（同じ人が 2 つの作業を同時にできない）も考えていません。CPM の手順は、1 日ずつ最も安い組を選ぶ方法で、何日も縮めるときに、いつも全体の費用が最小になるとは限りません。

## 14.6 練習問題

| 種類 | 問題 |
| :--- | :--- |
| 想起 | 本文を閉じて、最早結合点時刻と最遅結合点時刻の求め方と、余裕の式を、紙に書いてください |
| 生成 | 余裕が 1 日以上ある作業（ダミーを除く）の名前を、名前の順に返す関数 `non_critical(activities)` を、テストから書いてください |
| 多様 | 図の計画で、結合点 2 の最遅結合点時刻を、手で計算してから確かめてください。結合点 2 から出るのは、C（4 日、結合点 4 の最遅は 8 日）とダミー（結合点 3 の最遅は 5 日）です |
| 交互 | 第 13 章の復習です。粗利益 400 円、平均在庫高（原価）250 円の部門の GMROI はいくつですか |

??? note "解答（先に自分で取り組んでから、開いてください）"

    **想起**: 14.3 の「最早と最遅、余裕」と見比べます。

    **生成**: 余裕の辞書から、1 日以上の作業を選びます。

    ```python
    def non_critical(activities: dict[str, Activity]) -> list[str]:
        floats = total_floats(activities)
        return sorted(
            name
            for name, activity in activities.items()
            if floats[name] > 0 and activity.duration > 0
        )


    def test_余裕のある作業を名前の順に返す() -> None:
        assert non_critical(EXAMPLE) == ["A", "C", "F"]
    ```

    **多様**: min(8 − 4, 5 − 0) = 4 日です。

    ```python
    def test_多様の解答() -> None:
        assert latest_times(EXAMPLE)[2] == 4
    ```

    **交互**: 400 ÷ 250 = 1.6 です。

    ```python
    def test_交互の解答() -> None:
        result = gmroi(pd.Series({"x": 400}), pd.Series({"x": 250}))
        assert result["x"] == pytest.approx(1.6)
    ```

## 14.7 振り返り

- 予想は当たりましたか。3 つ目の問いで全体が 9 日になると考えた人は、クリティカルパスでない作業を縮めたときに何が起きるかを、余裕で説明してください
- 第 6 章の部品表の展開と、この章の結合点の並べ方の、似ている所と違う所を挙げてください

## 14.8 まとめ

- 作業をアローダイアグラムの矢線にし、`graphlib` のトポロジカル順序で、最早・最遅結合点時刻を求めた
- 余裕が 0 の作業をつないで、クリティカルパスを求めた
- CPM で、クリティカルパスの上の安い作業の組から縮め、期間の短縮にかかる費用を求めた

第 15 章では、作業を機械に割り当てる順序をジョンソン法で決め、ガントチャートで描きます。
