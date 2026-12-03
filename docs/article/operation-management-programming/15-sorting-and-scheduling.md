---
type: Article
title: "第 15 章: 並べ替えと日程計画"
description: "2 台の機械を通る仕事の順序をジョンソン法で決め、横棒グラフのガントチャートで比べる。sorted の key で並べ替え、フォワードとバックワードのスケジューリングと、工数計画の余力を計算する。"
tags: [article,operation-management-programming,python]
status: draft
generated: { by: claude-code, at: 2026-12-03T00:00:00Z }
---

# 第 15 章: 並べ替えと日程計画

## 15.1 この章の地図

第 14 章では、作業の順序が決まった計画の日程を求めました。この章では、順序そのものを決めます。2 台の機械を同じ順に通る仕事が何件かあるとき、どの順に流せば全部が早く終わるかを、**ジョンソン法** で求めます。ジョンソン法は「決まった規則で並べ替える」手順なので、**`sorted` の `key`** で書けます。結果は、横棒グラフの **ガントチャート** で比べます。

![元の順とジョンソン法の順のガントチャート](images/ch15-gantt.png)

図は、5 件の仕事（A〜E）を、前の機械 M1 と後の機械 M2 に通したガントチャートです。上は名前の順、下はジョンソン法の順です。名前の順では、M2 が前の仕事を待って空く時間が多く、全部が終わるまで 30 かかります。ジョンソン法の順（EACDB）では 25 で終わります。

| 項目 | 内容 |
| :--- | :--- |
| 運営管理の題材 | 生産計画（手順計画・工数計画・日程計画、大日程・中日程・小日程）、工数計画と余力管理、フォワードとバックワード、ガントチャート、ジョンソン法、ディスパッチング法。段取り替え、生産の方式（オーダエントリー、生産座席予約、一個流し、ポカヨケ） |
| 新しく使う Python | `sorted` の `key`（と `reverse`）、matplotlib の横棒グラフ（`barh`） |
| あわせて出てくる | `lambda`、`plt.subplots(2, 1)`（上下に 2 つのグラフ） |
| ファイル | 実装: `lib/chapter15/scheduling.py`、`lib/chapter15/plot.py`（図）／テスト: `test/chapter15/`（自分で書くときは `practice/chapter15/`） |
| 前提 | [第 14 章](14-graph-and-pert.md) の日程と所要時間の考え方、[第 6 章](06-modules-and-mrp.md) のデータクラス |

### 式とコードの対応

| 運営管理の式・手順 | コードの名前 |
| :--- | :--- |
| ジョンソン法: 前の機械の時間 ≦ 後の機械の時間の仕事を、前の機械の短い順に前へ。残りを、後の機械の長い順に後ろへ | `johnson_order` |
| ガントチャート: 仕事ごと・機械ごとの始まりと終わり | `gantt_bars`、`Bar` |
| 総所要時間（メイクスパン）= 後の機械が最後の仕事を終える時刻 | `makespan` |
| フォワード: 開始日から前へ積む。バックワード: 納期から後ろへ積む | `forward_schedule`、`backward_schedule` |
| 余力 = 能力 − 負荷 | `spare_capacity` |

## 15.2 予想する

紙で答えてから、先へ進みます。

1. 仕事 P（前の機械 5、後の機械 1）、Q（6、3）、R（2、4）を、ジョンソン法ではどの順に流しますか
2. 3 日、2 日、4 日の 3 つの工程を、納期の 20 日目に終わるようにバックワードで積むと、最初の工程はいつ始めますか
3. 仕事 P（4、4）と Q（5、1）を、P → Q と Q → P の順に流すと、総所要時間はそれぞれいくつですか

## 15.3 日程計画の考え方

### 生産計画の 3 つの計画

生産計画は、何を、どの順で、いつ作るかを決めます。大きく 3 つに分けます。

| 計画 | 決めること |
| :--- | :--- |
| **手順計画** | 製品を作る工程の順と、各工程の作業の方法・時間 |
| **工数計画** | 工程ごとの仕事の量（**負荷**）と、こなせる量（**能力**）を比べ、過不足をならす |
| **日程計画** | 各工程を、いつ始めていつ終えるか |

日程計画は、期間の長さで、**大日程**（半年〜1 年。製品の種類と量）、**中日程**（1〜3 か月。月ごとの生産と資材の手配）、**小日程**（数日〜1 週間。機械と人への割り当て）に分けます。この章のジョンソン法は、小日程の計画です。

### 工数計画と余力

能力から負荷を引いた **余力** が負なら、その工程は仕事が多すぎます。残業や外注で能力を足すか、余力のある時期や工程に負荷を移します（**余力管理**）。余力が大きすぎる工程は、人や機械が遊んでいます。

### フォワードとバックワード

工程の日程の積み方は 2 つあります。

- **フォワード**（前向き）: 開始できる日から、工程を前から順に積みます。いつ終わるかがわかります
- **バックワード**（後ろ向き）: 納期から、工程を後ろから逆に積みます。いつまでに始めればよいかがわかり、早く作りすぎて在庫を持つことを避けられます。始まりが過去になったら、そのままでは間に合いません

### ガントチャートとジョンソン法

**ガントチャート** は、横に時間をとり、機械や人ごとに、仕事の始まりから終わりまでを横棒で描く図です。どの機械がいつ空いているかが一目でわかります。

仕事が何件もあり、すべてが前の機械 → 後の機械の同じ順に流れるとき、全部が終わるまでの **総所要時間**（メイクスパン）を最も短くする順序は、**ジョンソン法** で求められます。

1. 仕事を、前の機械の時間が後の機械の時間以下のもの（前の組）と、それ以外（後ろの組）に分ける
2. 前の組を、前の機械の時間の短い順に、前から並べる。後の機械が早く動き始められる
3. 後ろの組を、後の機械の時間の長い順に、後ろに並べる。最後の仕事の後の機械の時間が短いほど、早く終わる

教科書では「すべての時間から最小のものを探し、前の機械なら前へ、後の機械なら後ろへ置き、その仕事を消す」を繰り返す形で書くことも多く、結果の順序は同じ考え方です。機械が 3 台以上のときや、流れる順が仕事ごとに違うときは、ジョンソン法はそのままでは使えません。現場では、納期の早い順、作業時間の短い順など、簡単な規則で次の仕事を選ぶ **ディスパッチング法** も使います。

### 段取りと生産の方式

ガントチャートの棒と棒の間には、品種を切り替える準備（**段取り替え**）の時間が入ることがあります。機械を止めて行う **内段取り** を、機械を動かしながら行う **外段取り** に移すと、止まる時間を減らせます。段取り替えを 10 分未満にすることを **シングル段取り** と呼びます。

受注のしかたにも、いくつかの方式があります。**オーダエントリー方式** は、受注した注文を、生産中の製品の仕様に割り込ませる方式です。**生産座席予約方式** は、工場の生産の枠（座席）を先に示し、受注ごとに枠を予約して納期を約束する方式です。部品を 1 個ずつ工程に流す **一個流し** は、工程の間の仕掛品を減らします。作業の誤りを、仕組みで防ぐ工夫が **ポカヨケ** です。

人と機械が一緒に働く作業では、人と機械のそれぞれが、いつ働き、いつ待っているかを、ガントチャートと同じ横の時間の軸で並べて描きます（**連合作業分析**、マン・マシンチャート）。

## 15.4 プログラミング

### sorted の key

```text
>>> sorted(["pear", "fig", "apple"], key=len)
['fig', 'pear', 'apple']
>>> sorted(["pear", "fig", "apple"], key=len, reverse=True)
['apple', 'pear', 'fig']
>>> jobs = {"P": (5, 1), "Q": (6, 3)}
>>> sorted(jobs, key=lambda job: jobs[job][1])
['P', 'Q']
```

- `sorted(並び, key=関数)` は、要素そのものではなく、関数の値の順に並べます。`key=len` は文字数の順です
- `reverse=True` で大きい順になります。`key` の値が同じ要素は、元の並びの順のまま残ります（安定な並べ替え）
- `lambda 引数: 式` は、名前のない小さな関数です。辞書を `sorted` に渡すと、キー（仕事の名前）が並びます。`lambda job: jobs[job][1]` は、仕事の後の機械の時間です

### Red と Green: ジョンソン法

`practice/chapter15/` を作り、`practice/chapter15/test_scheduling.py` にテストを書きます。

<!-- replay: imports practice/chapter15/test_scheduling.py -->
```python
import pytest

from practice.chapter15.scheduling import johnson_order

JOBS = {"A": (3, 6), "B": (7, 2), "C": (4, 4), "D": (5, 8), "E": (2, 3)}
```

<!-- replay: add practice/chapter15/test_scheduling.py -->
```python
def test_ジョンソン法は前の機械が短い仕事を前に_後の機械が短い仕事を後ろに置く() -> (
    None
):
    # 前: E(2)・A(3)・C(4)・D(5) を前の機械の短い順。後ろ: B だけ
    assert johnson_order(JOBS) == ["E", "A", "C", "D", "B"]


def test_後ろに置く仕事は後の機械の長い順() -> None:
    jobs = {"P": (5, 1), "Q": (6, 3), "R": (2, 4)}
    assert johnson_order(jobs) == ["R", "Q", "P"]


def test_2つの機械の時間が同じ仕事は前に置く() -> None:
    assert johnson_order({"P": (4, 4), "Q": (5, 1)}) == ["P", "Q"]


def test_同じ時間の仕事は元の並びのまま() -> None:
    assert johnson_order({"P": (2, 5), "Q": (2, 6)}) == ["P", "Q"]


@pytest.mark.parametrize("jobs", [{}, {"A": (3, -1)}])
def test_仕事は1つ以上で時間は0以上(jobs: dict[str, tuple[int, int]]) -> None:
    with pytest.raises(ValueError, match="仕事"):
        johnson_order(jobs)
```

- 2 台の機械の時間が同じ仕事は、前の組に入れます。どちらに入れても、総所要時間は変わりません
- 時間が同じ仕事どうしは、辞書の並びの順のままにします。テストで決めておくと、結果がいつも同じになります

<!-- replay: run -->
```text
ModuleNotFoundError: No module named 'practice.chapter15.scheduling'
```

<!-- replay: set practice/chapter15/scheduling.py -->
```python
"""日程計画。ジョンソン法、ガントチャートの棒、フォワードとバックワード、余力。"""


def _check_jobs(jobs: dict[str, tuple[int, int]]) -> None:
    if not jobs or any(t < 0 for times in jobs.values() for t in times):
        raise ValueError("仕事は 1 つ以上で、時間は 0 以上でなければならない")


def johnson_order(jobs: dict[str, tuple[int, int]]) -> list[str]:
    """2 台の機械を同じ順に通る仕事の、総所要時間が最も短い順序（ジョンソン法）。

    前の機械の時間が後の機械以下の仕事を、前の機械の短い順に前へ並べ、
    残りの仕事を、後の機械の長い順に後ろへ並べる。
    """
    _check_jobs(jobs)
    front = [job for job, (first, second) in jobs.items() if first <= second]
    back = [job for job, (first, second) in jobs.items() if first > second]
    front_sorted = sorted(front, key=lambda job: jobs[job][0])
    back_sorted = sorted(back, key=lambda job: jobs[job][1], reverse=True)
    return front_sorted + back_sorted
```

- 前の組と後ろの組は、リストの内包表記で分けます。`for job, (first, second) in jobs.items()` は、値のタプルをその場で 2 つの名前に分けます
- 後ろの組は、`reverse=True` で、後の機械の長い順にします

<!-- replay: run -->
```text
6 passed
```

### ガントチャートの棒と総所要時間

<!-- replay: imports practice/chapter15/test_scheduling.py -->
```python
import pytest

from practice.chapter15.scheduling import Bar, gantt_bars, johnson_order, makespan
```

<!-- replay: add practice/chapter15/test_scheduling.py -->
```python
def test_総所要時間は後の機械が最後の仕事を終える時刻() -> None:
    assert makespan(["A", "B", "C", "D", "E"], JOBS) == 30
    assert makespan(johnson_order(JOBS), JOBS) == 25


def test_ガントチャートの棒は機械ごとの始まりと終わり() -> None:
    bars = gantt_bars(["E", "A"], JOBS)
    assert bars == [
        Bar("E", 1, 0, 2),
        Bar("A", 1, 2, 5),
        Bar("E", 2, 2, 5),
        Bar("A", 2, 5, 11),
    ]


def test_後の機械は前の機械が終わるまで待つ() -> None:
    # 後の機械は E を 5 に終えるが、B が前の機械を出る 9 まで待つ
    bars = gantt_bars(["E", "B"], JOBS)
    assert Bar("B", 2, 9, 11) in bars


def test_並びにない仕事は計算しない() -> None:
    with pytest.raises(ValueError, match="仕事"):
        makespan(["A", "Z"], JOBS)
```

<!-- replay: run -->
```text
ImportError: cannot import name 'Bar'
```

<!-- replay: imports practice/chapter15/scheduling.py -->
```python
"""日程計画。ジョンソン法、ガントチャートの棒、フォワードとバックワード、余力。"""

from dataclasses import dataclass
```

<!-- replay: add practice/chapter15/scheduling.py -->
```python
@dataclass(frozen=True)
class Bar:
    """ガントチャートの 1 本の棒。仕事 job を、機械 machine で start から end まで。"""

    job: str
    machine: int
    start: int
    end: int


def gantt_bars(order: list[str], jobs: dict[str, tuple[int, int]]) -> list[Bar]:
    """仕事を order の順に 2 台の機械に通したときの棒。前の機械の棒が先。"""
    _check_jobs(jobs)
    if any(job not in jobs for job in order):
        raise ValueError("並びに、仕事の表にない仕事がある")
    first_end = second_end = 0
    firsts: list[Bar] = []
    seconds: list[Bar] = []
    for job in order:
        first, second = jobs[job]
        firsts.append(Bar(job, 1, first_end, first_end + first))
        first_end += first
        start = max(first_end, second_end)
        seconds.append(Bar(job, 2, start, start + second))
        second_end = start + second
    return firsts + seconds


def makespan(order: list[str], jobs: dict[str, tuple[int, int]]) -> int:
    """総所要時間。後の機械が最後の仕事を終える時刻。"""
    return max((bar.end for bar in gantt_bars(order, jobs)), default=0)
```

- 前の機械は、仕事を次々に続けて処理します（`first_end` が積み上がる）
- 後の機械は、その仕事が前の機械を出た時刻（`first_end`）と、自分が前の仕事を終えた時刻（`second_end`）の、遅いほうから始めます。前の機械の仕事を待つ間が、図の空きです
- `first_end = second_end = 0` は、2 つの名前に同じ値を入れる書き方です

<!-- replay: run -->
```text
10 passed
```

### フォワード、バックワード、余力

<!-- replay: imports practice/chapter15/test_scheduling.py -->
```python
from collections.abc import Callable

import pytest

from practice.chapter15.scheduling import (
    Bar,
    backward_schedule,
    forward_schedule,
    gantt_bars,
    johnson_order,
    makespan,
    spare_capacity,
)
```

<!-- replay: add practice/chapter15/test_scheduling.py -->
```python
def test_フォワードは開始日から工程を順に積む() -> None:
    assert forward_schedule([3, 2, 4], start=10) == [(10, 13), (13, 15), (15, 19)]


def test_バックワードは納期から工程を逆に積む() -> None:
    assert backward_schedule([3, 2, 4], due=20) == [(11, 14), (14, 16), (16, 20)]


def test_バックワードの始まりが過去なら間に合わない() -> None:
    assert backward_schedule([3, 2, 4], due=5)[0] == (-4, -1)


@pytest.mark.parametrize("schedule", [forward_schedule, backward_schedule])
def test_工程の時間は0以上(
    schedule: Callable[[list[int], int], list[tuple[int, int]]],
) -> None:
    with pytest.raises(ValueError, match="工程"):
        schedule([3, -1], 0)


def test_余力は能力から負荷を引く_負なら能力が足りない() -> None:
    loads = {"cut": 30, "weld": 45, "paint": 40}
    assert spare_capacity(loads, capacity=40) == {"cut": 10, "weld": -5, "paint": 0}


def test_能力は正でなければならない() -> None:
    with pytest.raises(ValueError, match="能力"):
        spare_capacity({"cut": 30}, capacity=0)
```

<!-- replay: run -->
```text
ImportError: cannot import name 'backward_schedule'
```

<!-- replay: add practice/chapter15/scheduling.py -->
```python
def _check_steps(durations: list[int]) -> None:
    if any(d < 0 for d in durations):
        raise ValueError("工程の時間は 0 以上でなければならない")


def forward_schedule(durations: list[int], start: int) -> list[tuple[int, int]]:
    """フォワード: 開始日から、工程を前から順に積んだ（始まり、終わり）の並び。"""
    _check_steps(durations)
    schedule = []
    for duration in durations:
        schedule.append((start, start + duration))
        start += duration
    return schedule


def backward_schedule(durations: list[int], due: int) -> list[tuple[int, int]]:
    """バックワード: 納期から、工程を後ろから逆に積んだ（始まり、終わり）の並び。"""
    _check_steps(durations)
    return forward_schedule(durations, due - sum(durations))


def spare_capacity(loads: dict[str, int], capacity: int) -> dict[str, int]:
    """工程ごとの余力 = 能力 − 負荷。負なら、能力が足りない（負荷が多すぎる）。"""
    if capacity <= 0:
        raise ValueError("能力は正でなければならない")
    return {process: capacity - load for process, load in loads.items()}
```

- バックワードは、納期から工程の合計を引いた日を開始日にして、フォワードで積めば同じ結果になります。逆向きの繰り返しを書き直さずに済みます

<!-- replay: run -->
```text
17 passed
```

### 図

`lib/chapter15/plot.py` の `plot_gantt(e_first)` は、例の仕事（定数 `EXAMPLE_JOBS`）の E の前の機械の時間を差し替え、名前の順とジョンソン法の順のガントチャートを、上下に描きます。

- `plt.subplots(2, 1, sharex=True)` は、上下に 2 つのグラフを作り、横の軸を揃えます
- `ax.barh(縦の位置, 長さ, left=始まり, color=色)` は、横棒を 1 本描きます。第 7 章の `bar`（縦棒）を横にしたもので、`left` で棒の左端を決めます。M1 を上、M2 を下の行にします
- 2 つのグラフで同じ描き方をするので、`_draw` にまとめています

図のテスト（`test/chapter15/test_plot.py`）は、棒の数と位置、題名の順序と総所要時間を確かめます。

### Refactor

時間の確かめは `_check_jobs` と `_check_steps` に、バックワードはフォワードに任せています。総所要時間は、ガントチャートの棒の終わりの最大として求め、2 台の機械の動きを 2 回書かずに済ませています。完成形は `lib/chapter15/` で、完成形のテストには、自分で書いたものに、境界の値のテスト（時間 0 の仕事と工程、仕事のない並び、能力 1）と、図のテストを足しています。

```bash
uv run pytest test/chapter15
```

```text
25 passed
```

### 予想の答え合わせ

次の内容を `practice/chapter15/answer.py` に保存して、`uv run python -m practice.chapter15.answer` で実行します。

```python
from lib.chapter15.scheduling import backward_schedule, johnson_order, makespan

print(johnson_order({"P": (5, 1), "Q": (6, 3), "R": (2, 4)}))
print(backward_schedule([3, 2, 4], due=20)[0][0])
jobs = {"P": (4, 4), "Q": (5, 1)}
print(makespan(["P", "Q"], jobs), makespan(["Q", "P"], jobs))
```

```text
['R', 'Q', 'P']
11
10 13
```

- 1 つ目の問い: 前の組は R（2 ≦ 4）だけ、後ろの組は P と Q で、後の機械の長い順に Q（3）、P（1）です。**R → Q → P** です
- 2 つ目の問い: 20 − (3 + 2 + 4) = **11 日目** です
- 3 つ目の問い: P → Q は **10**、Q → P は **13** です。Q を先にすると、後の機械は Q の 1 だけ動いて、P が前の機械を出る 9 まで待ちます

### ノートブックで試す

`notebooks/ch15_sorting_and_scheduling.ipynb` を開き（起動は `uv run jupyter lab --notebook-dir notebooks`）、Run All Cells で実行します。仕事 E の前の機械の時間をスライダーで動かします。初期値（2）では、ジョンソン法の順は EACDB で、総所要時間は 25 です。4 にすると、E は後ろの組に移って ACDEB になります。

## 15.5 規則で言うと

1. **順序を決める規則は、「何の順に並べるか」（`key`）として書く**
2. **後の機械を待たせない。** 前の機械が短い仕事を先に、後の機械が短い仕事を最後に置く
3. **納期から逆に積むと、いつまでに始めればよいかがわかる**

| 混同しやすい点 | 違い（コードで言うと） |
| :--- | :--- |
| 前の組と後ろの組の並べ方 | 前の組は前の機械の時間の **短い** 順（`key=…[0]`）、後ろの組は後の機械の時間の **長い** 順（`key=…[1]`、`reverse=True`）です |
| フォワードとバックワード | `forward_schedule` は開始日から、`backward_schedule` は納期から積みます。バックワードの始まりが負なら、間に合いません |
| 余力と負荷 | `spare_capacity` は能力から負荷を引いた値で、負が能力不足です |
| `bar` と `barh` | `bar` は縦棒で、`barh` は横棒です。`barh` の棒の始まりは `left` で決めます |
| 内段取りと外段取り | 内段取りは機械を止めて行い、外段取りは機械を動かしながら行います |

**このモデルが成り立たない場面**: ジョンソン法は、機械が 2 台で、すべての仕事が同じ順に流れ、時間が決まっていて、段取り替えの時間がない場合の方法です。機械の故障や急ぎの仕事の割り込みがあると、計画どおりには流れません。余力の計算では、工程の能力を 1 つの数にしていて、人の熟練の違いは考えていません。

## 15.6 練習問題

| 種類 | 問題 |
| :--- | :--- |
| 想起 | 本文を閉じて、ジョンソン法の 3 つの手順を、紙に書いてください |
| 生成 | 能力が足りない（余力が負の）工程の名前を、余力の小さい順に返す関数 `overloaded(loads, capacity)` を、テストから書いてください |
| 多様 | 例の 5 件の仕事を、ジョンソン法の順に流すと、M2 が最初の仕事 E を始めるのはいつですか。手で考えてから確かめてください |
| 交互 | 第 14 章の復習です。作業 A（結合点 1 → 2、2 日）と B（2 → 3、5 日）だけの計画の、全体の所要時間はいくつですか |

??? note "解答（先に自分で取り組んでから、開いてください）"

    **想起**: 15.3 の「ガントチャートとジョンソン法」と見比べます。

    **生成**: 余力の辞書を、負のものだけにして、値の順に並べます。

    ```python
    def overloaded(loads: dict[str, int], capacity: int) -> list[str]:
        spare = spare_capacity(loads, capacity)
        short = [process for process, value in spare.items() if value < 0]
        return sorted(short, key=lambda process: spare[process])


    def test_能力が足りない工程を余力の小さい順に返す() -> None:
        loads = {"cut": 50, "weld": 45, "paint": 30}
        assert overloaded(loads, capacity=40) == ["cut", "weld"]
    ```

    **多様**: E は M1 で 0 から 2 まで処理されるので、M2 は **2** から始めます。

    ```python
    def test_多様の解答() -> None:
        bars = gantt_bars(johnson_order(EXAMPLE_JOBS), EXAMPLE_JOBS)
        assert Bar("E", 2, 2, 5) in bars
    ```

    **交互**: 2 + 5 = 7 日です。

    ```python
    def test_交互の解答() -> None:
        plan = {"A": Activity(1, 2, 2), "B": Activity(2, 3, 5)}
        assert project_duration(plan) == 7
    ```

## 15.7 振り返り

- 予想は当たりましたか。3 つ目の問いで、Q → P のときに M2 がどこで待っているかを、ガントチャートを描いて確かめてください
- `sorted` の `key` を使うと、並べ替えの規則を、比べ方を書かずに表せました。これまでの章で、`key` を使えば短く書けた所はありますか

## 15.8 まとめ

- `sorted` の `key` と `reverse` で、ジョンソン法の順序を決めた
- 2 台の機械の動きをガントチャートの棒にし、`barh` で描いて、総所要時間を比べた
- フォワードとバックワードで工程を積み、工数計画の余力を求めた

第 16 章では、工場の製品と工程の表を集計し、レイアウトと VE を分析します。
