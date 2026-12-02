---
type: Article
title: "第 4 章: 関数と標準時間"
description: "作業の標準時間（レイティング、外掛け法と内掛け法の余裕率）と、運搬の平均活性示数を関数にしながら、引数の既定値・キーワード引数・関数から関数を呼ぶ書き方を学ぶ。"
tags: [article,operation-management-programming,python]
status: draft
generated: { by: claude-code, at: 2026-12-02T00:00:00Z }
---

# 第 4 章: 関数と標準時間

## 4.1 この章の地図

この章では、作業 1 回にかける時間の基準である **標準時間** を求める関数を作ります。あわせて、運搬のしやすさを測る **平均活性示数** も関数にします。Python では、関数の書き方をくわしく学びます。

![外掛け法と内掛け法の標準時間](images/ch04-standard-time.png)

図は、観測した時間の平均が 50 秒の作業を、レイティング係数 120、余裕率 20% で計算した例です。どちらの棒も、下は正味時間（Normal）60 秒です。上に積む余裕時間（Allowance）が、外掛け法（External）では 12 秒、内掛け法（Internal）では 15 秒で、同じ「余裕率 20%」でも、標準時間が違います。

| 項目 | 内容 |
| :--- | :--- |
| 運営管理の題材 | 標準時間（正味時間、レイティング、外掛け法と内掛け法の余裕率）、運搬の活性示数と平均活性示数 |
| 新しく使う Python | 関数（引数の既定値、キーワード引数）、関数から関数を呼ぶ |
| あわせて出てくる | キーワード専用の引数（`*`）、`min`・`max`、空のリストの判定 |
| ファイル | 実装: `lib/chapter04/standard_time.py`、`lib/chapter04/handling.py`、`lib/chapter04/plot.py`（図）／テスト: `test/chapter04/`（自分で書くときは `practice/chapter04/`） |
| 前提 | [第 3 章](03-containers-and-jan-code.md) の、リストと `in` |

### 式とコードの対応

| 運営管理の式 | コードの名前 |
| :--- | :--- |
| 正味時間 = 観測時間 × レイティング係数 ÷ 100 | `normal_time` |
| 外掛け法: 標準時間 = 正味時間 × (1 + 余裕率) | `standard_time_external` |
| 内掛け法: 標準時間 = 正味時間 ÷ (1 − 余裕率) | `standard_time_internal` |
| 観測時間 → 正味時間 → 標準時間 | `standard_time` |
| 平均活性示数 = 停滞の活性示数の合計 ÷ 停滞の数 | `average_activity_index` |

## 4.2 予想する

紙で答えてから、先へ進みます。

1. ある作業者の作業を観測したら、1 回の平均が 50 秒でした。この作業者は標準より速いと判断して、レイティング係数を 120 にします。正味時間は何秒ですか
2. 正味時間が 60 秒、余裕率が 20% です。外掛け法と内掛け法の標準時間は、それぞれ何秒ですか
3. 工程の中で、品物が 4 か所で止まっています。それぞれの置き方の活性示数が 0、2、2、4 のとき、平均活性示数はいくつですか

## 4.3 標準時間と運搬の考え方

### IE と作業測定

工場の仕事のやり方を調べて、良くする技術を **IE**（Industrial Engineering）といいます。IE は、大きく 2 つに分かれます。

| 分野 | 何をするか | 主な手法 |
| :--- | :--- | :--- |
| 方法研究 | 仕事の **やり方** を調べて、むだを省く | 工程分析、動作分析（サーブリッグ分析）、運搬分析 |
| 作業測定 | 仕事にかかる **時間** を測って、基準を決める | ストップウォッチ法、ワークサンプリング（第 8 章）、PTS 法 |

### 標準時間

**標準時間** は、決められた方法と設備で、その仕事に慣れた作業者が、普通の速さで作業したときに、1 回の仕事にかかる時間です。生産の計画（第 15 章の工数計画）や、ラインの編成（第 5 章）の基準になります。標準時間は、2 つの部分からできています。

- **正味時間**: 作業そのものにかかる時間
- **余裕時間**: 作業の途中で避けられない遅れ（材料の補充、打ち合わせ、疲れ、用便など）に見込む時間

ストップウォッチで測った時間（**観測時間**）は、その作業者の速さに左右されます。そこで、観測した作業者の速さを、標準の速さ（100）と比べた値 **レイティング係数** で補正して、正味時間にします。

- 正味時間 = 観測時間 × レイティング係数 ÷ 100

速い作業者はレイティング係数が 100 より大きく、遅い作業者は 100 より小さくなります。速い人の観測時間は短いので、係数を掛けて長くします。

### 外掛け法と内掛け法

**余裕率** は、余裕時間の割合です。何を分母にするかで、2 つの方式があります。

| 方式 | 余裕率の定義 | 標準時間 |
| :--- | :--- | :--- |
| 外掛け法 | 余裕時間 ÷ 正味時間 | 正味時間 × (1 + 余裕率) |
| 内掛け法 | 余裕時間 ÷ (正味時間 + 余裕時間) | 正味時間 ÷ (1 − 余裕率) |

内掛け法の分母（正味時間 + 余裕時間）は、標準時間そのものです。第 2 章の値入率で、売価値入率と原価値入率の分母が違ったのと、同じ形の違いです。同じ率なら、内掛け法のほうが、標準時間が長くなります。

標準時間を決める方法には、ストップウォッチ法のほかに、過去の記録から決める **実績資料法**、作業の要素ごとの時間の表を組み合わせる **標準時間資料法**、人の基本の動作ごとに決まった時間を足す **PTS 法** があります。

### 運搬の活性示数

工程の中で、品物が止まっている（停滞している）ときの置き方は、次に運び出すまでの手間を決めます。運び出すには、**まとめる・起こす・持ち上げる・持っていく** の 4 つの手間がかかります。このうち、すでに済んでいる手間の数を **活性示数** といいます。

| 活性示数 | 置き方 | 残っている手間 |
| :--- | :--- | :--- |
| 0 | 床や台に、ばらばらに置いてある | まとめる・起こす・持ち上げる・持っていく |
| 1 | 箱などに、まとめてある | 起こす・持ち上げる・持っていく |
| 2 | パレットや枕木の上にあり、すぐ持ち上げられる | 持ち上げる・持っていく |
| 3 | 台車などに載っている | 持っていく |
| 4 | コンベヤなどで、動いている | なし |

工程全体の運搬のしやすさは、停滞しているか所の活性示数の平均（**平均活性示数**）で見ます。平均活性示数が低い工程は、置き方を変えると、運搬の手間を減らせます。運搬を工程の流れに沿って記録する手法を **運搬工程分析** といい、活性示数は、その記録の中で、置き方を表す記号（台記号）と組み合わせて使います。

## 4.4 プログラミング

### 関数の書き方

これまでも関数を書いてきました。この章では、関数の **引数**（呼ぶときに渡す値）の渡し方を、くわしく見ます。

```text
def normal_time(observed: float, rating_percent: int = 100) -> float:
```

- `rating_percent: int = 100` の `= 100` は、**既定値** です。呼ぶときに省くと、100 を使います
- 呼ぶときは、`normal_time(50, 120)` のように並びの順に渡すことも、`normal_time(observed=50, rating_percent=120)` のように名前を付けて渡すこと（**キーワード引数**）もできます
- 既定値のある引数は、既定値のない引数の後に書きます

### Red と Green: 正味時間

`practice/chapter04/` を作り（`mkdir practice/chapter04`）、`practice/chapter04/test_standard_time.py` にテストを書きます。

<!-- replay: imports practice/chapter04/test_standard_time.py -->
```python
from practice.chapter04.standard_time import normal_time
```

<!-- replay: add practice/chapter04/test_standard_time.py -->
```python
def test_正味時間は観測時間にレイティング係数を掛けた時間() -> None:
    assert normal_time(observed=50, rating_percent=120) == 60


def test_レイティングを省くと観測時間がそのまま正味時間になる() -> None:
    assert normal_time(observed=50) == 50


def test_遅い作業者のレイティングは100より小さい() -> None:
    assert normal_time(observed=80, rating_percent=75) == 60
```

<!-- replay: run -->
```text
ModuleNotFoundError: No module named 'practice.chapter04.standard_time'
```

`practice/chapter04/standard_time.py` に、式を書きます。

<!-- replay: set practice/chapter04/standard_time.py -->
```python
def normal_time(observed: float, rating_percent: int = 100) -> float:
    return observed * rating_percent / 100
```

<!-- replay: run -->
```text
3 passed
```

2 つ目のテストは、既定値が 100 であることを確かめています。観測した作業者が標準の速さのときは、レイティング係数を書かなくてよい、という約束です。

### 入力の範囲を決める

観測時間がマイナスになることはありません。レイティング係数が 0 以下だと、正味時間が 0 やマイナスになってしまいます。`import pytest` を足して、テストを書きます。

<!-- replay: imports practice/chapter04/test_standard_time.py -->
```python
import pytest

from practice.chapter04.standard_time import normal_time
```

<!-- replay: add practice/chapter04/test_standard_time.py -->
```python
def test_観測時間は0以上でなければならない() -> None:
    assert normal_time(observed=0, rating_percent=120) == 0
    with pytest.raises(ValueError, match="観測時間は 0 以上"):
        normal_time(observed=-1)


@pytest.mark.parametrize("rating", [0, -1])
def test_レイティング係数は0より大きくなければならない(rating: int) -> None:
    with pytest.raises(ValueError, match="レイティング係数は 0 より大きく"):
        normal_time(observed=50, rating_percent=rating)
```

<!-- replay: run -->
```text
3 failed, 3 passed
```

<!-- replay: set practice/chapter04/standard_time.py -->
```python
def normal_time(observed: float, rating_percent: int = 100) -> float:
    """正味時間 = 観測時間 × レイティング係数 ÷ 100 を返す。標準の速さが 100。"""
    if observed < 0:
        raise ValueError("観測時間は 0 以上でなければならない")
    if rating_percent <= 0:
        raise ValueError("レイティング係数は 0 より大きくなければならない")
    return observed * rating_percent / 100
```

<!-- replay: run -->
```text
6 passed
```

### 外掛け法と内掛け法

2 つの方式を、別の関数にします。`import` を書き換えて、テストを足します。

<!-- replay: imports practice/chapter04/test_standard_time.py -->
```python
import pytest

from practice.chapter04.standard_time import (
    normal_time,
    standard_time_external,
    standard_time_internal,
)
```

<!-- replay: add practice/chapter04/test_standard_time.py -->
```python
def test_外掛け法は正味時間に余裕率の分を足す() -> None:
    assert standard_time_external(normal=60, allowance_rate=0.2) == pytest.approx(72)


def test_内掛け法は正味時間を1から余裕率を引いた値で割る() -> None:
    assert standard_time_internal(normal=60, allowance_rate=0.2) == pytest.approx(75)


def test_同じ余裕率なら内掛け法のほうが長い() -> None:
    external = standard_time_external(normal=60, allowance_rate=0.1)
    internal = standard_time_internal(normal=60, allowance_rate=0.1)
    assert external < internal


def test_余裕率が0ならどちらも正味時間() -> None:
    assert standard_time_external(normal=60, allowance_rate=0) == 60
    assert standard_time_internal(normal=60, allowance_rate=0) == 60


def test_余裕率はマイナスにできない() -> None:
    with pytest.raises(ValueError, match="余裕率は 0 以上"):
        standard_time_external(normal=60, allowance_rate=-0.1)
    with pytest.raises(ValueError, match="余裕率は 0 以上 1 未満"):
        standard_time_internal(normal=60, allowance_rate=-0.1)


def test_内掛け法の余裕率は1未満() -> None:
    with pytest.raises(ValueError, match="余裕率は 0 以上 1 未満"):
        standard_time_internal(normal=60, allowance_rate=1)


def test_外掛け法の余裕率は1以上でもよい() -> None:
    assert standard_time_external(normal=60, allowance_rate=1) == 120
```

`60 * 1.2` は、小数の誤差で `72.0` ちょうどになりません（第 2 章）。時間は小数のまま扱うので、`pytest.approx` で比べます。

<!-- replay: run -->
```text
ImportError: cannot import name 'standard_time_external'
```

<!-- replay: add practice/chapter04/standard_time.py -->
```python
def standard_time_external(normal: float, allowance_rate: float) -> float:
    """外掛け法: 標準時間 = 正味時間 × (1 + 余裕率)。余裕率 = 余裕時間 ÷ 正味時間。"""
    if allowance_rate < 0:
        raise ValueError("余裕率は 0 以上でなければならない")
    return normal * (1 + allowance_rate)


def standard_time_internal(normal: float, allowance_rate: float) -> float:
    """内掛け法: 標準時間 = 正味時間 ÷ (1 − 余裕率)。余裕率 = 余裕時間 ÷ 標準時間。"""
    if not 0 <= allowance_rate < 1:
        raise ValueError("余裕率は 0 以上 1 未満でなければならない")
    return normal / (1 - allowance_rate)
```

- 内掛け法の余裕率は、標準時間に占める割合なので、1（100%）に届きません。1 だと、0 で割ることになります
- 外掛け法の余裕率は、正味時間に対する割合なので、1 以上もありえます

<!-- replay: run -->
```text
13 passed
```

### 関数から関数を呼ぶ

観測時間から標準時間までを、1 回で求める関数を作ります。中で、ここまでの関数を呼びます。どちらの方式で計算するかは、引数 `method` で選びます。

<!-- replay: imports practice/chapter04/test_standard_time.py -->
```python
import pytest

from practice.chapter04.standard_time import (
    normal_time,
    standard_time,
    standard_time_external,
    standard_time_internal,
)
```

<!-- replay: add practice/chapter04/test_standard_time.py -->
```python
def test_観測時間から標準時間を求める() -> None:
    time = standard_time(50, rating_percent=120, allowance_rate=0.2)
    assert time == pytest.approx(72)


def test_方式を指定すると内掛け法で求める() -> None:
    time = standard_time(50, rating_percent=120, allowance_rate=0.2, method="internal")
    assert time == pytest.approx(75)


def test_レイティングと余裕を省くと観測時間になる() -> None:
    assert standard_time(50) == 50


def test_知らない方式は受け付けない() -> None:
    with pytest.raises(ValueError, match="external か internal"):
        standard_time(50, method="outer")
```

<!-- replay: run -->
```text
ImportError: cannot import name 'standard_time'
```

<!-- replay: add practice/chapter04/standard_time.py -->
```python
def standard_time(
    observed: float,
    rating_percent: int = 100,
    allowance_rate: float = 0.0,
    *,
    method: str = "external",
) -> float:
    """観測時間から、正味時間を経て、標準時間を返す。method は external か internal。"""
    normal = normal_time(observed, rating_percent)
    if method == "external":
        return standard_time_external(normal, allowance_rate)
    if method == "internal":
        return standard_time_internal(normal, allowance_rate)
    raise ValueError("method は external か internal で指定する")
```

- 引数の並びの `*` より後ろの引数は、**キーワード専用** です。`method="internal"` と、名前を付けて渡さなければなりません。`standard_time(50, 120, 0.2, "internal")` のように渡すと、エラーになります。文字列の取り違えを防ぎ、呼ぶ側のコードで、何を選んだかが読めるようにするためです
- `==` は、文字列が同じかを比べます
- 入力の確かめは、呼んだ先の関数（`normal_time` など）がしています。同じ確かめを、ここで書き直す必要はありません

<!-- replay: run -->
```text
17 passed
```

### 平均活性示数

運搬の関数は、別のファイルにします。`practice/chapter04/test_handling.py` にテストを書きます。活性示数の並びは、リストで渡します。

<!-- replay: set practice/chapter04/test_handling.py -->
```python
import pytest

from practice.chapter04.handling import average_activity_index


def test_平均活性示数は停滞の活性示数の平均() -> None:
    assert average_activity_index([0, 2, 2, 4]) == 2


def test_割り切れない平均は小数になる() -> None:
    assert average_activity_index([0, 1, 1]) == pytest.approx(2 / 3)


def test_活性示数は0から4() -> None:
    assert average_activity_index([0]) == 0
    assert average_activity_index([4]) == 4


@pytest.mark.parametrize("indices", [[-1, 2], [2, 5]])
def test_範囲の外の活性示数は受け付けない(indices: list[int]) -> None:
    with pytest.raises(ValueError, match="0 から 4"):
        average_activity_index(indices)


def test_停滞がなければ平均は求められない() -> None:
    with pytest.raises(ValueError, match="停滞が 1 つもない"):
        average_activity_index([])
```

<!-- replay: run -->
```text
ModuleNotFoundError: No module named 'practice.chapter04.handling'
```

`practice/chapter04/handling.py` に、実装を書きます。

<!-- replay: set practice/chapter04/handling.py -->
```python
def average_activity_index(indices: list[int]) -> float:
    """平均活性示数 = 停滞の活性示数の合計 ÷ 停滞の数 を返す。活性示数は 0 から 4。"""
    if not indices:
        raise ValueError("停滞が 1 つもない")
    if min(indices) < 0 or max(indices) > 4:
        raise ValueError("活性示数は 0 から 4 でなければならない")
    return sum(indices) / len(indices)
```

- `not indices` は、リストが空のときに `True` です。空のリストは、`if` の中では偽として扱われます
- `min` と `max` は、リストの最小と最大です。全部の値を 1 つずつ調べなくても、両端の 2 つを調べれば、範囲の外の値があるか分かります

<!-- replay: run -->
```text
23 passed
```

### Refactor

関数を小さく分けたので、`standard_time` は、何をどの順で計算するかだけを書いた関数になりました。式を変えるときは、変える関数が 1 つで済みます。完成形は `lib/chapter04/` で、自分で書いたテストに、割り切れない正味時間が小数になること、レイティング係数が 1 でもよいこと、棒が目盛りの位置にあることの 3 件を足しています。章のテスト（図のテストを含む）は、次のとおりです。

```bash
uv run pytest test/chapter04
```

```text
31 passed
```

### 予想の答え合わせ

次の内容を `practice/chapter04/answer.py` に保存して、`uv run python -m practice.chapter04.answer` で実行します。

```python
from lib.chapter04.handling import average_activity_index
from lib.chapter04.standard_time import (
    normal_time,
    standard_time_external,
    standard_time_internal,
)

print(normal_time(50, rating_percent=120))
print(f"{standard_time_external(60, 0.2):.1f} {standard_time_internal(60, 0.2):.1f}")
print(average_activity_index([0, 2, 2, 4]))
```

```text
60.0
72.0 75.0
2.0
```

- 1 つ目の問い: 50 × 120 ÷ 100 = 60 秒です。速い作業者の観測時間を、標準の速さに直すと長くなります
- 2 つ目の問い: 外掛け法は 60 × 1.2 = 72 秒、内掛け法は 60 ÷ 0.8 = 75 秒です
- 3 つ目の問い: (0 + 2 + 2 + 4) ÷ 4 = 2 です

### ノートブックで試す

`notebooks/ch04_functions_and_standard_time.ipynb` を開き（起動は `uv run jupyter lab --notebook-dir notebooks`）、Run All Cells で実行します。スライダーでレイティング係数と余裕率を動かし、余裕率が大きいほど、2 つの方式の差が開くことを確かめます。

## 4.5 規則で言うと

1. **1 つの式を 1 つの関数にし、組み合わせる関数を別に作る**
2. **よく使う値は既定値にする。** 省いたときの意味を、テストで決める
3. **取り違えやすい引数は、キーワード専用にする**

| 混同しやすい点 | 違い（コードで言うと） |
| :--- | :--- |
| 外掛け法と内掛け法 | 余裕率の分母が、`normal`（正味時間）か、標準時間かの違いです。式では `normal * (1 + rate)` と `normal / (1 - rate)` になります |
| 観測時間と正味時間 | 正味時間は、観測時間に `rating_percent / 100` を掛けて、作業者の速さを補正した時間です |
| レイティング係数の大小 | 速い作業者ほど大きくなります。観測時間が短い分を、係数で長く直します |
| 活性示数と平均活性示数 | 活性示数は 1 か所の置き方、平均活性示数は工程全体の停滞の平均です |

**このモデルが成り立たない場面**: レイティング係数は、観測する人の判断で決まります。同じ作業でも、観測する人によって正味時間が変わることがあります。また、余裕率は、作業の内容や職場の条件ごとに決める値で、この章の 20% は例です。平均活性示数は、置き方の手間だけを見ていて、運ぶ距離や重さは表しません。

## 4.6 練習問題

| 種類 | 問題 |
| :--- | :--- |
| 想起 | 本文を閉じて、外掛け法と内掛け法の、余裕率の定義と標準時間の式を紙に書いてください |
| 生成 | 内掛け法の余裕率を、外掛け法の余裕率に換算する関数 `to_external_rate(internal_rate)` を、テストから書いてください（ヒント: 第 2 章の `to_markup_on_cost` と同じ形です） |
| 多様 | 観測時間の平均 40 秒、レイティング係数 90、余裕率 10% の作業の標準時間を、2 つの方式で求めてください |
| 交互 | 第 1 章の復習です。標準時間 75 秒の作業を、1 日 480 分の利用できる時間のうち、420 分稼働して繰り返しました。稼働率はいくつで、標準時間どおりなら何回できますか |

??? note "解答（先に自分で取り組んでから、開いてください）"

    **想起**: 4.3 の「外掛け法と内掛け法」の表と見比べます。

    **生成**: 内掛け法の余裕率 r は、余裕時間 ÷ 標準時間です。正味時間は標準時間の (1 − r) 倍なので、外掛け法の余裕率は r ÷ (1 − r) です。

    ```python
    def to_external_rate(internal_rate: float) -> float:
        return internal_rate / (1 - internal_rate)


    def test_内掛けの余裕率を外掛けに換算すると同じ標準時間になる() -> None:
        rate = to_external_rate(0.2)
        assert rate == pytest.approx(0.25)
        assert standard_time_external(60, rate) == pytest.approx(
            standard_time_internal(60, 0.2)
        )
    ```

    **多様**: 正味時間は 40 × 90 ÷ 100 = 36 秒です。外掛け法は 36 × 1.1 = 39.6 秒、内掛け法は 36 ÷ 0.9 = 40 秒です。

    ```python
    def test_多様の解答() -> None:
        assert standard_time(40, 90, 0.1) == pytest.approx(39.6)
        assert standard_time(40, 90, 0.1, method="internal") == pytest.approx(40)
    ```

    **交互**: 稼働率は 420 ÷ 480 = 0.875 です。420 分は 25,200 秒なので、25,200 ÷ 75 = 336 回です。

    ```python
    def test_交互の解答() -> None:
        assert operating_rate(420, 480) == 0.875
        assert 420 * 60 // 75 == 336
    ```

## 4.7 振り返り

- 予想は当たりましたか。2 つ目の問いで、2 つの方式が同じ値になると考えた人は、どこを読み違えましたか
- 引数をキーワード専用にしたほうがよい関数を、ここまでの章から 1 つ探してください

## 4.8 まとめ

- 正味時間・外掛け法・内掛け法・平均活性示数を関数にした
- 引数の既定値、キーワード引数、キーワード専用の引数を使い分けた
- 小さな関数を組み合わせて、観測時間から標準時間までを求めた

[第 5 章](05-control-flow-and-line-balancing.md) では、`for` と `while` を使って、作業をラインの工程に割り付けます。
