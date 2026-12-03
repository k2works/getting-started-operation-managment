---
type: Article
title: "第 5 章: 制御フローとラインバランシング"
description: "ライン生産のサイクルタイム・編成効率・バランスロス率と、作業の工程への割り付けを関数にしながら、if・for・while の制御フローを学ぶ。"
tags: [article,operation-management-programming,python]
status: draft
generated: { by: claude-code, at: 2026-12-02T00:00:00Z }
---

# 第 5 章: 制御フローとラインバランシング

## 5.1 この章の地図

この章では、流れ作業の **ライン** で、作業を工程（作業者の持ち場）に、むらなく割り振る **ラインバランシング** を、Python で書きます。割り付けは、「条件に合う作業を探して、入らなくなるまで繰り返す」手順です。Python の `if`・`for`・`while` を使います。

![工程ごとの作業時間とサイクルタイム](images/ch05-pitch-diagram.png)

図は、6 つの作業（合計 150 秒）を、サイクルタイム 60 秒で 3 つの工程（S1〜S3）に割り付けた結果です。棒が工程ごとの作業時間、赤い線がサイクルタイムです。このような図を **ピッチダイアグラム** といいます。棒と線の間のすき間が、作業者の手待ちです。

| 項目 | 内容 |
| :--- | :--- |
| 運営管理の題材 | サイクルタイム、編成効率、バランスロス率、ピッチダイアグラム、作業の工程への割り付け。生産の形態、ライン生産とセル生産 |
| 新しく使う Python | 制御フロー（`if`・`elif`・`else`、`for`、`while`） |
| あわせて出てくる | `break`・`continue`、`None`、`range`、辞書の `items` |
| ファイル | 実装: `lib/chapter05/line_balancing.py`、`lib/chapter05/plot.py`（図）／テスト: `test/chapter05/`（自分で書くときは `practice/chapter05/`） |
| 前提 | [第 4 章](04-functions-and-standard-time.md) の、関数から関数を呼ぶ書き方。第 3 章の、リストと辞書 |

### 式とコードの対応

| 運営管理の式・手順 | コードの名前 |
| :--- | :--- |
| サイクルタイム = 稼働時間 ÷ 生産量 | `cycle_time` |
| 編成効率 = 作業時間の合計 ÷ (工程の数 × サイクルタイム) | `line_efficiency` |
| バランスロス率 = 1 − 編成効率 | `balance_loss_rate` |
| 最小の工程の数 = 作業時間の合計 ÷ サイクルタイム（切り上げ） | `minimum_stations` |
| 作業を工程に割り付ける | `assign_stations` |

## 5.2 予想する

紙で答えてから、先へ進みます。

1. 1 日の稼働時間 8 時間（28,800 秒）で、製品を 480 個作ります。サイクルタイムは何秒ですか
2. 作業時間の合計が 150 秒のラインを、サイクルタイム 60 秒、3 つの工程で編成しました。編成効率とバランスロス率は、それぞれ何 % ですか
3. 同じ作業を、サイクルタイム 45 秒で編成すると、工程は最小でいくつ必要ですか

## 5.3 ラインバランシングの考え方

### 生産の形態

ラインを考える前に、生産の形を整理します。

| 分け方 | 種類 |
| :--- | :--- |
| 注文との関係 | **受注生産**（注文を受けてから作る）、**見込生産**（売れる量を予測して、先に作る） |
| 品種と生産量 | 多品種少量生産、中品種中量生産、少品種多量生産 |
| 作り方の流れ | **個別生産**（1 つずつ）、**ロット生産**（まとまった数ずつ）、**連続生産**（同じものを続けて） |

少品種多量の見込生産では、作業を工程に分けて、製品を一定の間隔で流す **ライン生産方式** がよく使われます。1 つの品種だけを流す単一品種のラインと、複数の品種を流す多品種のライン（品種を混ぜて流す混合ライン、時期で切り替える切替ライン）があります。

### サイクルタイムと編成効率

ラインから製品が 1 つ出てくる間隔を **サイクルタイム** といいます。

- サイクルタイム = 稼働時間 ÷ 生産量

各工程は、サイクルタイムの間に、自分の作業を終えなければなりません。工程の作業時間がサイクルタイムより短いと、その差だけ作業者が待ちます。どれだけ待ちが少ないかを表すのが **編成効率** で、待ちの割合が **バランスロス率** です。

- 編成効率 = 作業時間の合計 ÷ (工程の数 × サイクルタイム)
- バランスロス率 = 1 − 編成効率

### 作業を工程に割り付ける

作業には、「この作業は、あの作業が済んでからでないとできない」という順序（**先行関係**）があります。この章では、次の規則で、作業を工程に割り付けます。

1. 新しい工程を開き、残りの時間をサイクルタイムにする
2. まだ割り付けていない作業のうち、先行する作業がすべて済んでいて、残りの時間に入るものを探す
3. 見つかったら、その中で **最も長い作業** を工程に入れて、残りの時間から引き、2 に戻る
4. 見つからなければ、その工程を閉じて、1 に戻る。すべての作業を割り付けたら終わる

長い作業を先に入れるのは、短い作業を後に残したほうが、残りの時間のすき間を埋めやすいからです。ただし、この規則は、いつも最小の工程の数になるとは限りません。工程の数の下限は、作業時間の合計 ÷ サイクルタイムを切り上げた数です。

例の 6 つの作業と、先行関係は次のとおりです。

| 作業 | A | B | C | D | E | F |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| 時間（秒） | 30 | 25 | 20 | 30 | 25 | 20 |
| 先行する作業 | なし | A | A | B | C | D と E |

### 改善の順と、ライン以外の方式

工程の作業を見直すときは、**ECRS** の順に考えます。なくせないか（Eliminate）、まとめられないか（Combine）、順番を入れ替えられないか（Rearrange）、簡単にできないか（Simplify）です。上から順に、効果が大きい見直しです。

品種が多く、量が少ない生産では、ラインの代わりに **セル生産方式** を使うことがあります。少人数（1 人のこともある）で、製品を最初から最後まで組み立てる方式で、作業者の移動を短くするために、設備を U 字に並べる（**U 字ライン**）ことがあります。製品を、組み合わせのきく部品のまとまり（モジュール）に分けて作る **モジュール生産** もあります。

## 5.4 プログラミング

### 条件分岐と繰り返し

```text
>>> load = 55
>>> if load > 60:
...     print("入らない")
... elif load == 60:
...     print("ちょうど")
... else:
...     print("手待ちあり")
...
手待ちあり
>>> for name, time in {"A": 30, "B": 25}.items():
...     print(name, time)
...
A 30
B 25
>>> stations = 0
>>> while stations * 60 < 150:
...     stations += 1
...
>>> stations
3
```

- `if` / `elif` / `else` は、上から順に条件を調べ、最初に真になった所だけを実行します
- `for 名前 in 並び:` は、リストや辞書の中身を、1 つずつ取り出して繰り返します。辞書の `items()` は、キーと値の組を取り出します
- `while 条件:` は、条件が真の間、繰り返します。繰り返しの中で条件が変わらないと、終わらなくなります
- 繰り返しの中の `continue` は、残りを飛ばして次の回へ進み、`break` は、繰り返しそのものを終えます

### Red と Green: サイクルタイム

`practice/chapter05/` を作り（`mkdir practice/chapter05`）、`practice/chapter05/test_line_balancing.py` にテストを書きます。

<!-- replay: imports practice/chapter05/test_line_balancing.py -->
```python
import pytest

from practice.chapter05.line_balancing import cycle_time
```

<!-- replay: add practice/chapter05/test_line_balancing.py -->
```python
def test_サイクルタイムは稼働時間を生産量で割った時間() -> None:
    assert cycle_time(available=28_800, output=480) == 60


@pytest.mark.parametrize("output", [0, -1])
def test_生産量が0以下ならサイクルタイムは求められない(output: int) -> None:
    with pytest.raises(ValueError, match="生産量は 1 以上"):
        cycle_time(available=28_800, output=output)
```

<!-- replay: run -->
```text
ModuleNotFoundError: No module named 'practice.chapter05.line_balancing'
```

`practice/chapter05/line_balancing.py` に書きます。時間は、秒の `int` で受け取ります。

<!-- replay: set practice/chapter05/line_balancing.py -->
```python
def cycle_time(available: int, output: int) -> float:
    """サイクルタイム = 稼働時間 ÷ 生産量 を返す。製品 1 個を送り出す間隔。"""
    if output <= 0:
        raise ValueError("生産量は 1 以上でなければならない")
    return available / output
```

<!-- replay: run -->
```text
3 passed
```

### 編成効率とバランスロス率

`import` を書き換えて、テストを足します。

<!-- replay: imports practice/chapter05/test_line_balancing.py -->
```python
import pytest

from practice.chapter05.line_balancing import (
    balance_loss_rate,
    cycle_time,
    line_efficiency,
)
```

<!-- replay: add practice/chapter05/test_line_balancing.py -->
```python
def test_編成効率は作業時間の合計を工程の数とサイクルタイムの積で割った値() -> None:
    assert line_efficiency([30, 25, 20, 30, 25, 20], stations=3, cycle=60) == (
        pytest.approx(150 / 180)
    )


def test_バランスロス率は1から編成効率を引いた値() -> None:
    loss = balance_loss_rate([30, 25, 20, 30, 25, 20], stations=3, cycle=60)
    assert loss == pytest.approx(30 / 180)


def test_むだのない編成では編成効率は1() -> None:
    assert line_efficiency([30, 30], stations=1, cycle=60) == 1
    assert balance_loss_rate([30, 30], stations=1, cycle=60) == 0


@pytest.mark.parametrize(("stations", "cycle"), [(0, 60), (3, 0)])
def test_工程の数とサイクルタイムは0より大きい(stations: int, cycle: float) -> None:
    with pytest.raises(ValueError, match="0 より大きく"):
        line_efficiency([30], stations=stations, cycle=cycle)
```

`parametrize` に 2 つの名前を渡すと、`(0, 60)` のような組で、2 つの引数を同時に変えられます。

<!-- replay: run -->
```text
ImportError: cannot import name 'balance_loss_rate'
```

<!-- replay: add practice/chapter05/line_balancing.py -->
```python
def line_efficiency(task_times: list[int], stations: int, cycle: float) -> float:
    """編成効率 = 作業時間の合計 ÷ (工程の数 × サイクルタイム) を返す。"""
    if stations <= 0 or cycle <= 0:
        raise ValueError("工程の数とサイクルタイムは 0 より大きくなければならない")
    return sum(task_times) / (stations * cycle)


def balance_loss_rate(task_times: list[int], stations: int, cycle: float) -> float:
    """バランスロス率 = 1 − 編成効率 を返す。"""
    return 1 - line_efficiency(task_times, stations, cycle)
```

<!-- replay: run -->
```text
8 passed
```

### while: 最小の工程の数

工程の数の下限は、作業時間の合計をサイクルタイムで割って、切り上げた数です。第 2 章では `divmod` で切り上げましたが、ここでは `while` で、「工程の数 × サイクルタイム」が合計に届くまで、工程を 1 つずつ増やします。

<!-- replay: imports practice/chapter05/test_line_balancing.py -->
```python
import pytest

from practice.chapter05.line_balancing import (
    balance_loss_rate,
    cycle_time,
    line_efficiency,
    minimum_stations,
)
```

<!-- replay: add practice/chapter05/test_line_balancing.py -->
```python
def test_最小の工程の数は合計をサイクルタイムで割って切り上げた数() -> None:
    assert minimum_stations([30, 25, 20, 30, 25, 20], cycle=60) == 3
    assert minimum_stations([30, 30], cycle=60) == 1
    assert minimum_stations([30, 31], cycle=60) == 2


def test_作業がなければ工程は0() -> None:
    assert minimum_stations([], cycle=60) == 0
```

ちょうど割り切れる場合（60 秒に 60 秒）と、1 秒だけはみ出す場合（61 秒）を、両方確かめます。

<!-- replay: run -->
```text
ImportError: cannot import name 'minimum_stations'
```

<!-- replay: add practice/chapter05/line_balancing.py -->
```python
def minimum_stations(task_times: list[int], cycle: int) -> int:
    """理論上の最小の工程の数（作業時間の合計 ÷ サイクルタイム の切り上げ）を返す。"""
    total = sum(task_times)
    stations = 0
    while stations * cycle < total:
        stations += 1
    return stations
```

`while` の条件が `<` なので、ちょうど合計に届いたところで止まります。`<=` にすると、割り切れるときに 1 つ多くなります。

<!-- replay: run -->
```text
10 passed
```

### 作業を工程に割り付ける

5.3 の規則を、コードにします。作業の時間は辞書（作業の名前 → 秒）で、先行関係も辞書（作業の名前 → 先行する作業の名前のリスト）で渡します。先行する作業がない作業は、辞書に書きません。

テストでは、**入力の順のまま詰めるだけでは通らない** 例を使います。2 つ目の工程は、辞書の順（C が先）ではなく、長い D が先に入るはずです。`import` の後に、例の作業を定数として書きます。

<!-- replay: imports practice/chapter05/test_line_balancing.py -->
```python
import pytest

from practice.chapter05.line_balancing import (
    assign_stations,
    balance_loss_rate,
    cycle_time,
    line_efficiency,
    minimum_stations,
)

TIMES = {"A": 30, "B": 25, "C": 20, "D": 30, "E": 25, "F": 20}
PREDECESSORS = {"B": ["A"], "C": ["A"], "D": ["B"], "E": ["C"], "F": ["D", "E"]}
```

<!-- replay: add practice/chapter05/test_line_balancing.py -->
```python
def test_先行作業が済んだ中から長い作業を先に割り付ける() -> None:
    stations = assign_stations(TIMES, PREDECESSORS, cycle=60)
    assert stations == [["A", "B"], ["D", "C"], ["E", "F"]]


def test_サイクルタイムを延ばすと工程が減る() -> None:
    stations = assign_stations(TIMES, PREDECESSORS, cycle=90)
    assert stations == [["A", "B", "D"], ["C", "E", "F"]]


def test_サイクルタイムと同じ長さの作業は1つの工程に入る() -> None:
    assert assign_stations({"A": 60, "B": 1}, {}, cycle=60) == [["A"], ["B"]]


def test_同じ長さなら先に書いた作業を選ぶ() -> None:
    assert assign_stations({"A": 20, "B": 20}, {}, cycle=30) == [["A"], ["B"]]


def test_サイクルタイムより長い作業は割り付けられない() -> None:
    with pytest.raises(ValueError, match="作業 B の時間"):
        assign_stations({"A": 30, "B": 61}, {}, cycle=60)


def test_先行作業が見つからなければ割り付けられない() -> None:
    with pytest.raises(ValueError, match="先行する作業"):
        assign_stations({"A": 30, "B": 20}, {"B": ["X"]}, cycle=60)
```

1 つ目のテストを、手で確かめます。工程 1 は、A（30 秒）の後、B（25 秒）と C（20 秒）が候補になり、長い B を入れて、残りは 5 秒です。工程 2 は、C と D が候補で、長い D（30 秒）、次に C（20 秒）を入れて、残りは 10 秒です。E（25 秒）は入りません。工程 3 は、E と F です。

<!-- replay: run -->
```text
ImportError: cannot import name 'assign_stations'
```

実装は、3 つの関数に分けます。

<!-- replay: add practice/chapter05/line_balancing.py -->
```python
def _is_ready(
    name: str, predecessors: dict[str, list[str]], assigned: list[str]
) -> bool:
    """先行する作業が、すべて割り付け済みか。"""
    for before in predecessors.get(name, []):
        if before not in assigned:
            return False
    return True


def _longest_fit(
    times: dict[str, int],
    predecessors: dict[str, list[str]],
    assigned: list[str],
    remaining: int,
) -> str | None:
    """割り付けられる作業のうち、最も長いものを返す。なければ None。"""
    best: str | None = None
    for name, time in times.items():
        if name in assigned or time > remaining:
            continue
        if not _is_ready(name, predecessors, assigned):
            continue
        if best is None or time > times[best]:
            best = name
    return best


def assign_stations(
    times: dict[str, int], predecessors: dict[str, list[str]], cycle: int
) -> list[list[str]]:
    """作業を、工程に割り付ける。工程ごとに、先行する作業が済んだ作業のうち、
    残りの時間に入る最も長い作業を選ぶことを、入らなくなるまで繰り返す。"""
    for task, time in times.items():
        if time > cycle:
            raise ValueError(f"作業 {task} の時間が、サイクルタイムより長い")
    assigned: list[str] = []
    stations: list[list[str]] = []
    while len(assigned) < len(times):
        station: list[str] = []
        remaining = cycle
        name = _longest_fit(times, predecessors, assigned, remaining)
        if name is None:
            raise ValueError("先行する作業が見つからない作業がある")
        while name is not None:
            station.append(name)
            assigned.append(name)
            remaining -= times[name]
            name = _longest_fit(times, predecessors, assigned, remaining)
        stations.append(station)
    return stations
```

- `_is_ready` は、先行する作業を 1 つずつ調べ、まだのものが見つかったら、すぐ `False` を返します。最後まで見つからなければ `True` です
- `_longest_fit` は、条件に合わない作業を `continue` で飛ばし、残った作業のうち最も長いものを覚えておきます。`None` は「値がない」ことを表す値で、戻り値の型 `str | None` は「文字列か `None`」です。`time > times[best]` の `>` を `>=` にすると、同じ長さのときに後の作業が選ばれ、4 つ目のテストが落ちます
- `assign_stations` の外側の `while` は工程を 1 つずつ開き、内側の `while` は、入る作業がなくなるまで工程に詰めます
- 新しい工程を開いたのに、最初の作業が見つからないときは、先行する作業が存在しない（名前の誤りなど）か、先行関係が輪になっています。そのまま繰り返すと終わらないので、エラーにします

<!-- replay: run -->
```text
16 passed
```

### Refactor

規則の 2・3（探す・選ぶ）を `_longest_fit` に、先行関係の判定を `_is_ready` に分けたので、`assign_stations` は、5.3 の規則の 1〜4 の流れだけを読めます。完成形は `lib/chapter05/line_balancing.py` で、完成形のテストは、自分で書いた 16 件に、サイクルタイムの境界（割り切れない、生産量が 1、1 秒未満）の 3 件を足しています。章のテスト（図のテストを含む）は、次のとおりです。

```bash
uv run pytest test/chapter05
```

```text
25 passed
```

### 予想の答え合わせ

次の内容を `practice/chapter05/answer.py` に保存して、`uv run python -m practice.chapter05.answer` で実行します。

```python
from lib.chapter05.line_balancing import (
    balance_loss_rate,
    cycle_time,
    line_efficiency,
    minimum_stations,
)

times = [30, 25, 20, 30, 25, 20]
print(cycle_time(28_800, 480))
print(f"{line_efficiency(times, 3, 60):.1%} {balance_loss_rate(times, 3, 60):.1%}")
print(minimum_stations(times, 45))
```

```text
60.0
83.3% 16.7%
4
```

- 1 つ目の問い: 28,800 ÷ 480 = 60 秒です
- 2 つ目の問い: 150 ÷ (3 × 60) = 83.3%、バランスロス率は 16.7% です。3 つの工程で、合わせて 30 秒の手待ちがあります
- 3 つ目の問い: 150 ÷ 45 = 3.33… なので、切り上げて 4 つです

### ノートブックで試す

`notebooks/ch05_control_flow_and_line_balancing.ipynb` を開き（起動は `uv run jupyter lab --notebook-dir notebooks`）、Run All Cells で実行します。スライダーでサイクルタイムを動かし、工程の数と編成効率が変わる様子を確かめます。サイクルタイムを延ばしても、工程の数が減らなければ、編成効率は下がります。

## 5.5 規則で言うと

1. **繰り返しは、終わる条件を先に決める。** 進まなくなる場合（作業が見つからない）は、エラーにする
2. **探索の規則は、入力の順と違う答えになる例でテストする**
3. **同じ値のときの選び方を、テストで決める**

| 混同しやすい点 | 違い（コードで言うと） |
| :--- | :--- |
| サイクルタイムと作業時間 | サイクルタイムは `available / output` で決まる、ライン全体の間隔です。作業時間は、作業ごとの値（`times` の値）です |
| 編成効率とバランスロス率 | 足して 1 になります。`balance_loss_rate` は `1 - line_efficiency(...)` です |
| 最小の工程の数と、割り付けた工程の数 | `minimum_stations` は先行関係を見ない下限、`assign_stations` は先行関係を守った結果です。後のほうが多くなることがあります |
| `continue` と `break` | `continue` はその回の残りを飛ばし、`break` は繰り返しを終えます |

**このモデルが成り立たない場面**: この章の作業時間は、毎回同じだと仮定しています。実際の作業時間はばらつくので、サイクルタイムぎりぎりの工程では、遅れが出ます。また、この章の規則は、作業を分けられない前提です。1 つの作業をサイクルタイムより短くするには、作業そのものを見直す（ECRS）か、同じ工程を 2 つ並べるなどの工夫が要ります。

## 5.6 練習問題

| 種類 | 問題 |
| :--- | :--- |
| 想起 | 本文を閉じて、編成効率の式と、割り付けの規則の 4 つの手順を、紙に書いてください |
| 生成 | 割り付けた結果から、工程ごとの作業時間の合計のリストを返す関数 `station_loads(times, stations)` を、テストから書いてください |
| 多様 | 例の 6 つの作業を、サイクルタイム 75 秒で割り付けると、どうなりますか。工程の数と編成効率を、手で確かめてから計算してください |
| 交互 | 第 4 章の復習です。作業 A は、レイティング係数 120 の作業者が、平均 25 秒で行いました。正味時間は何秒ですか |

??? note "解答（先に自分で取り組んでから、開いてください）"

    **想起**: 5.1 の「式とコードの対応」と、5.3 の手順と見比べます。

    **生成**: テストと実装の例です。

    ```python
    def station_loads(times: dict[str, int], stations: list[list[str]]) -> list[int]:
        loads = []
        for station in stations:
            load = 0
            for name in station:
                load += times[name]
            loads.append(load)
        return loads


    def test_工程ごとの作業時間の合計() -> None:
        times = {"A": 30, "B": 25, "C": 20}
        assert station_loads(times, [["A", "B"], ["C"]]) == [55, 20]
    ```

    **多様**: 工程 1 は A、B、C（75 秒）、工程 2 は D、E、F（75 秒）です。2 つの工程にちょうど収まり、編成効率は 150 ÷ (2 × 75) = 100% です。

    ```python
    def test_多様の解答() -> None:
        times = {"A": 30, "B": 25, "C": 20, "D": 30, "E": 25, "F": 20}
        before = {"B": ["A"], "C": ["A"], "D": ["B"], "E": ["C"], "F": ["D", "E"]}
        stations = assign_stations(times, before, cycle=75)
        assert stations == [["A", "B", "C"], ["D", "E", "F"]]
        assert line_efficiency(list(times.values()), len(stations), 75) == 1
    ```

    **交互**: 25 × 120 ÷ 100 = 30 秒です。例の作業 A の時間は、この正味時間に当たります。

    ```python
    def test_交互の解答() -> None:
        assert normal_time(25, 120) == 30
    ```

## 5.7 振り返り

- 予想は当たりましたか。3 つ目の問いで、3 と答えた人は、何を見落としましたか
- `while` が終わらなくなる書き方を、1 つ考えてください。この章の `assign_stations` では、何がそれを防いでいますか

## 5.8 まとめ

- サイクルタイム・編成効率・バランスロス率・最小の工程の数を関数にした
- 作業の割り付けを、`for` で候補を探し、`while` で詰める手順として書いた
- 入力の順と違う答えになる例と、同じ長さのときの例で、規則をテストした

[第 6 章](06-modules-and-mrp.md) では、モジュール・例外・データクラスを使って、部品表から資材の所要量を計算します。
