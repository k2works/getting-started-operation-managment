---
type: Article
title: "第 2 章: 型と変数、値入率"
description: "小売業の値入率（売価基準と原価基準）と売価の決め方を関数にしながら、整数と小数の型、変数、f 文字列、小数の誤差を学ぶ。"
tags: [article,operation-management-programming,python]
status: draft
generated: { by: claude-code, at: 2026-12-02T00:00:00Z }
---

# 第 2 章: 型と変数、値入率

## 2.1 この章の地図

この章では、小売業で売価を決めるときに使う **値入率** を、Python の関数にします。同時に、Python の値の **型** と、小数の計算の落とし穴を学びます。

![売価の内訳と、2 つの値入率の換算](images/ch02-markup.png)

図は、原価 700 円の商品に、売価の 30% の値入をした例です。左は売価（Price）の内訳で、下が原価（Cost）、上が値入額（Markup）です。右は、売価を基準にした値入率（横軸）と、原価を基準にした値入率（縦軸）の関係で、赤い点が今の商品です。同じ値入でも、基準が違うと率が違い、その差は値入率が大きいほど開きます。

| 項目 | 内容 |
| :--- | :--- |
| 運営管理の題材 | 値入率（売価基準と原価基準）、売価の決め方、2 つの値入率の換算 |
| 新しく使う Python | 型（`int`・`float`・`str`・`bool`）、変数と f 文字列 |
| あわせて出てくる | `//` と `divmod`、`pytest.approx`、`pytest.mark.parametrize` |
| ファイル | 実装: `lib/chapter02/markup.py`、`lib/chapter02/plot.py`（図）／テスト: `test/chapter02/`（自分で書くときは `practice/chapter02/`） |
| 前提 | [第 1 章](01-preparation-and-first-test.md) の、関数とテストの書き方 |

### 式とコードの対応

| 運営管理の式 | コードの名前 |
| :--- | :--- |
| 値入額 = 売価 − 原価 | 式の中の `price - cost` |
| 売価値入率 = 値入額 ÷ 売価 | `markup_on_price` |
| 原価値入率 = 値入額 ÷ 原価 | `markup_on_cost` |
| 売価 = 原価 ÷ (1 − 売価値入率) | `price_from_cost` |
| 原価値入率 = 売価値入率 ÷ (1 − 売価値入率) | `to_markup_on_cost` |
| 売価値入率 = 原価値入率 ÷ (1 + 原価値入率) | `to_markup_on_price` |

## 2.2 予想する

紙で答えてから、先へ進みます。

1. 原価 600 円の商品を、800 円で売ります。売価値入率と原価値入率は、それぞれ何 % ですか
2. 原価 700 円の商品に、売価値入率 30% の値入をします。売価は何円ですか
3. Python で `700 / (1 - 0.3)` を計算すると、何と表示されるでしょうか

## 2.3 値入の考え方

**値入**（ねいれ）は、仕入れた商品に、売価を付けることです。売価と原価の差を **値入額** といい、その割合を **値入率** といいます。値入率には、何を分母にするかで 2 つの種類があります。

| 種類 | 式 | 例（原価 600 円、売価 800 円） |
| :--- | :--- | :--- |
| 売価値入率（売価基準） | (売価 − 原価) ÷ 売価 | 200 ÷ 800 = 25% |
| 原価値入率（原価基準） | (売価 − 原価) ÷ 原価 | 200 ÷ 600 = 約 33.3% |

小売業では、売上高に対する割合で利益を見ることが多いので、売価値入率がよく使われます。値入率は「どれだけ売れたか」ではなく、**値札を付けた時点の計画** です。実際には、値下げや、万引き・破損などのロスがあるので、売れた後の粗利益率は、値入率より低くなるのが普通です（第 13 章）。

売価値入率から売価を決めるときは、次の式を使います。

- 売価 = 原価 ÷ (1 − 売価値入率)

「原価に 30% を足す」（700 × 1.3 = 910 円）と、それは原価値入率 30% の売価です。売価値入率で 30% にするには、700 ÷ 0.7 = 1,000 円にします。この取り違えが、値入率でいちばん多い間違いです。

### 売価の決め方

売価を決める方法には、原価に値入をする方法のほかにも、次のようなものがあります。この章で関数にするのは、原価から決める方法だけです。

| 方法 | 内容 |
| :--- | :--- |
| 原価に値入をする | 原価と、目標の値入率から売価を決める（この章） |
| ロスリーダー | 一部の商品を、利益が出ないほどの安い売価にして、来店のきっかけにする |
| EDLP | 特売をせずに、毎日、同じ安い売価で売る（Everyday Low Price） |
| プライスライン | 売価の種類を、いくつかの段階（たとえば 980 円、1,980 円、2,980 円）に絞る。その中で、よく売れる売価をプライスポイントという |

商品の仕入れと品揃えには、「適正な商品を、適正な場所で、適正な時期に、適正な量を、適正な価格で」という 5 つの適正があります。値入は、このうちの **適正な価格** を決める作業です。

## 2.4 プログラミング

### 型と変数

Python の値には、**型**（値の種類）があります。

| 型 | 意味 | 例 |
| :--- | :--- | :--- |
| `int` | 整数 | `700`、`1_000` |
| `float` | 小数（浮動小数点数） | `0.25` |
| `str` | 文字の並び（文字列） | `"売価"` |
| `bool` | 真か偽か | `True`、`False` |

**変数** は、値に付ける名前です。アプリのディレクトリで `uv run python` を実行すると、1 行ずつ試せます（終わるときは `exit()`）。

```text
>>> price = 800
>>> cost = 600
>>> price - cost
200
>>> type(price - cost)
<class 'int'>
>>> type((price - cost) / price)
<class 'float'>
>>> price > cost
True
>>> f"売価値入率は {(price - cost) / price:.1%} です"
'売価値入率は 25.0% です'
```

- `=` は、右の値に、左の名前を付けます
- `/` の結果は、割り切れても `float` になります。`//` は、割り算の結果を小数点以下で **切り下げた** 値で、整数どうしなら `int` です
- `>` のような比べる式の結果は、`bool` です
- `f"..."`（f 文字列）は、`{ }` の中の値を文章に埋め込みます。`:.1%` は小数第 1 位までの百分率、`:,` は 3 桁区切りです

この連載では、**金額や個数は `int`、比率は `float`** にします。

### Red と Green: 2 つの値入率

`practice/chapter02/` を作り（`mkdir practice/chapter02`）、テストを先に書きます。`practice/chapter02/test_markup.py` です。

比率の比べ方に注意します。1 ÷ 3 は、小数では割り切れません。そこで、テストでは `==` ではなく `pytest.approx`（ほぼ等しい）で比べます。

<!-- replay: imports practice/chapter02/test_markup.py -->
```python
import pytest

from practice.chapter02.markup import markup_on_cost, markup_on_price
```

<!-- replay: add practice/chapter02/test_markup.py -->
```python
def test_売価値入率は値入額を売価で割った値() -> None:
    assert markup_on_price(price=800, cost=600) == 0.25


def test_原価値入率は値入額を原価で割った値() -> None:
    assert markup_on_cost(price=800, cost=600) == pytest.approx(1 / 3)


def test_原価割れの値入率はマイナスになる() -> None:
    assert markup_on_price(price=400, cost=500) == -0.25
    assert markup_on_cost(price=400, cost=500) == -0.2
```

`uv run pytest practice/chapter02` を実行すると、実装がないので失敗します。

<!-- replay: run -->
```text
ModuleNotFoundError: No module named 'practice.chapter02.markup'
```

`practice/chapter02/markup.py` に、式をそのまま書きます。

<!-- replay: set practice/chapter02/markup.py -->
```python
def markup_on_price(price: int, cost: int) -> float:
    return (price - cost) / price


def markup_on_cost(price: int, cost: int) -> float:
    return (price - cost) / cost
```

<!-- replay: run -->
```text
3 passed
```

3 つ目のテストのように、売価が原価より安い（原価割れ）と、値入率はマイナスになります。これは、計算の誤りではなく、ロスリーダーのように、わざと付けることもある値です。

### 0 で割らない

売価が 0 円だと、売価値入率は計算できません。原価が 0 円だと、原価値入率は計算できません。値を変えて同じテストを繰り返すときは、`pytest.mark.parametrize` を使います。下の例では、1 つのテストの関数が、0 と −1 の 2 件のテストになります。

<!-- replay: add practice/chapter02/test_markup.py -->
```python
@pytest.mark.parametrize("price", [0, -1])
def test_売価が0以下なら売価値入率は計算できない(price: int) -> None:
    with pytest.raises(ValueError, match="売価は 1 円以上"):
        markup_on_price(price=price, cost=100)


@pytest.mark.parametrize("cost", [0, -1])
def test_原価が0以下なら原価値入率は計算できない(cost: int) -> None:
    with pytest.raises(ValueError, match="原価は 1 円以上"):
        markup_on_cost(price=100, cost=cost)
```

実行すると、4 件が失敗します（0 のときは `ZeroDivisionError`、−1 のときは、エラーにならずに計算してしまうからです）。

<!-- replay: run -->
```text
4 failed, 3 passed
```

入力を確かめる行と、何を返すかの説明（docstring）を足します。

<!-- replay: set practice/chapter02/markup.py -->
```python
def markup_on_price(price: int, cost: int) -> float:
    """売価値入率 = (売価 − 原価) ÷ 売価 を返す。0.25 は 25%。"""
    if price <= 0:
        raise ValueError("売価は 1 円以上でなければならない")
    return (price - cost) / price


def markup_on_cost(price: int, cost: int) -> float:
    """原価値入率 = (売価 − 原価) ÷ 原価 を返す。"""
    if cost <= 0:
        raise ValueError("原価は 1 円以上でなければならない")
    return (price - cost) / cost
```

<!-- replay: run -->
```text
7 passed
```

### 売価を決める: 小数の落とし穴

原価 700 円、売価値入率 30% の売価を、式のとおり `float` で計算してみます。

```text
>>> 700 / (1 - 0.3)
1000.0000000000001
>>> import math
>>> math.ceil(700 / (1 - 0.3))
1001
```

コンピューターは、小数を 2 進数で近似して持つので、わずかな誤差が出ます。1,000 円になるはずが、わずかに大きい値になり、1 円未満を切り上げると 1,001 円になってしまいます（`math.ceil` は、小数点以下を切り上げる関数です）。

そこで、値入率を **整数のパーセント**（30% なら `30`）で受け取り、整数のまま計算します。売価 = 原価 × 100 ÷ (100 − パーセント) です。割り切れないときの 1 円未満は、値入率が目標を下回らないように **切り上げる** と決めます。テストを先に書きます。

`import` を、次のように書き換えます。長い `import` は、`( )` で囲んで複数の行に分けられます。

<!-- replay: imports practice/chapter02/test_markup.py -->
```python
import pytest

from practice.chapter02.markup import (
    markup_on_cost,
    markup_on_price,
    price_from_cost,
)
```

<!-- replay: add practice/chapter02/test_markup.py -->
```python
def test_売価値入率から売価を決める() -> None:
    assert price_from_cost(cost=600, markup_percent=25) == 800


def test_小数の誤差で1円ずれない() -> None:
    assert price_from_cost(cost=700, markup_percent=30) == 1000


def test_売価の1円未満は切り上げる() -> None:
    assert price_from_cost(cost=1000, markup_percent=40) == 1667
    assert price_from_cost(cost=1, markup_percent=1) == 2


@pytest.mark.parametrize("percent", [-1, 100])
def test_範囲の外の値入率は受け付けない(percent: int) -> None:
    with pytest.raises(ValueError, match="値入率"):
        price_from_cost(cost=100, markup_percent=percent)
```

<!-- replay: run -->
```text
ImportError: cannot import name 'price_from_cost'
```

実装では、`divmod` を使います。`divmod(a, b)` は、`a // b`（切り下げた商）と、`a % b`（余り）の 2 つの値を返します。`price, remainder = ...` と書くと、2 つの値に、それぞれ名前が付きます。

```text
>>> divmod(100_000, 60)
(1666, 40)
```

余りがあれば、切り下げた商に 1 を足すと、切り上げになります。

<!-- replay: add practice/chapter02/markup.py -->
```python
def price_from_cost(cost: int, markup_percent: int) -> int:
    """原価と売価値入率（パーセント）から売価を返す。1 円未満は切り上げる。

    小数の割り算は誤差が出るので、整数のまま計算する。
    """
    if not 0 <= markup_percent < 100:
        raise ValueError("値入率は 0 以上 100 未満のパーセントで指定する")
    price, remainder = divmod(cost * 100, 100 - markup_percent)
    if remainder > 0:
        price += 1
    return price
```

- `0 <= markup_percent < 100` は、「0 以上で、かつ 100 未満」です。`not` を付けると、その範囲の外のときに `True` になります
- 値入率が 100% だと、`100 - markup_percent` が 0 になり、割り算ができません。範囲を確かめる行が、それを防ぎます
- `price += 1` は、`price = price + 1` と同じです

<!-- replay: run -->
```text
12 passed
```

1 円未満を切り上げるのは、この章で決めた仮定です。実際の店では、980 円のように、売価の末尾をそろえることがあります。**端数をどう扱うかは、必ずコードに書いて、テストで固定します。**

### 2 つの値入率を換算する

売価値入率 r を原価値入率にするには、r ÷ (1 − r) を計算します。逆は、r ÷ (1 + r) です。どちらも、値入額を、分母だけ取り替えた式です。

<!-- replay: imports practice/chapter02/test_markup.py -->
```python
import pytest

from practice.chapter02.markup import (
    markup_on_cost,
    markup_on_price,
    price_from_cost,
    to_markup_on_cost,
    to_markup_on_price,
)
```

<!-- replay: add practice/chapter02/test_markup.py -->
```python
def test_売価値入率を原価値入率に換算する() -> None:
    assert to_markup_on_cost(0.25) == pytest.approx(1 / 3)
    assert to_markup_on_cost(0) == 0


def test_原価値入率を売価値入率に換算する() -> None:
    assert to_markup_on_price(1 / 3) == pytest.approx(0.25)
    assert to_markup_on_price(1) == 0.5


def test_換算して戻すと元の値になる() -> None:
    assert to_markup_on_price(to_markup_on_cost(0.4)) == pytest.approx(0.4)


def test_売価値入率が1以上なら換算できない() -> None:
    with pytest.raises(ValueError, match="1 未満"):
        to_markup_on_cost(1)


def test_原価値入率がマイナス1以下なら換算できない() -> None:
    with pytest.raises(ValueError, match="-1 より大きく"):
        to_markup_on_price(-1)
```

<!-- replay: add practice/chapter02/markup.py -->
```python
def to_markup_on_cost(on_price: float) -> float:
    """売価値入率を、原価値入率に換算する。"""
    if on_price >= 1:
        raise ValueError("売価値入率は 1 未満でなければならない")
    return on_price / (1 - on_price)


def to_markup_on_price(on_cost: float) -> float:
    """原価値入率を、売価値入率に換算する。"""
    if on_cost <= -1:
        raise ValueError("原価値入率は -1 より大きくなければならない")
    return on_cost / (1 + on_cost)
```

<!-- replay: run -->
```text
17 passed
```

売価値入率は 1（100%）に届きません。売価のすべてが値入額になるのは、原価が 0 円のときだけだからです。原価値入率には、上限がありません。図の右の曲線が、横軸の 1 に近づくほど急に立ち上がるのは、このためです。

### Refactor

どの関数にも、引数と戻り値の型と、1 行の説明を付けました。引数の名前を `price`（売価）と `cost`（原価）にそろえたので、式をそのまま読めます。完成形は `lib/chapter02/markup.py` です。完成形のテストには、境界のテスト（原価と売価が同じ、売価が 1 円、原価が 1 円、値入率 0% と 99%）が、ほかに 5 件あります。章のテスト（図のテストを含む）は、次のとおりです。

```bash
uv run pytest test/chapter02
```

```text
28 passed
```

### 予想の答え合わせ

次の内容を `practice/chapter02/answer.py` に保存して、`uv run python -m practice.chapter02.answer` で実行します。

```python
from lib.chapter02.markup import markup_on_cost, markup_on_price, price_from_cost

print(f"{markup_on_price(800, 600):.1%} {markup_on_cost(800, 600):.1%}")
print(price_from_cost(700, 30))
print(700 / (1 - 0.3))
```

```text
25.0% 33.3%
1000
1000.0000000000001
```

- 1 つ目の問い: 値入額 200 円を、売価 800 円で割ると 25%、原価 600 円で割ると約 33.3% です
- 2 つ目の問い: 700 ÷ (1 − 0.3) = 1,000 円です。700 × 1.3 = 910 円と答えた人は、原価値入率で計算しています
- 3 つ目の問い: `1000.0000000000001` です。整数で計算する `price_from_cost` は、`1000` を返します

### ノートブックで試す

`notebooks/ch02_data_types_and_markup.ipynb` を開き（起動は `uv run jupyter lab --notebook-dir notebooks`）、Run All Cells で実行します。スライダーで原価と売価値入率を動かし、右の図の点が、値入率が大きいほど急な所へ動くことを確かめます。

## 2.5 規則で言うと

1. **金額は整数で持つ。** 小数の割り算の結果を、金額にそのまま使わない
2. **端数の扱いを決めて、テストで固定する**
3. **率は、分母を名前に入れる。** 「値入率」だけでは、どちらの基準か分からない

| 混同しやすい点 | 違い（コードで言うと） |
| :--- | :--- |
| 売価値入率と原価値入率 | 分子は同じ `price - cost` で、分母が `price` か `cost` かの違いです |
| 「原価に 30% を足す」と「売価値入率 30%」 | `cost * 1.3` は原価値入率 30% の売価、`cost / (1 - 0.3)` は売価値入率 30% の売価です |
| 値入率と粗利益率 | 値入率は値札を付けたときの計画、粗利益率は売れた後の実績です。値下げやロスの分だけ、粗利益率は低くなります |
| `/` と `//` | `/` は小数の結果、`//` は切り下げた結果です。マイナスの数では `-7 // 2` が `-4` になります |

**このモデルが成り立たない場面**: この章の値入率は、1 つの商品の値札についての計算です。売場全体の値入率は、売れた数で重みを付けた平均になるので、商品ごとの値入率を単純に平均しても求まりません（第 13 章）。また、仕入れの値引きや、売った後の値下げは、この章の式に入っていません。

## 2.6 練習問題

| 種類 | 問題 |
| :--- | :--- |
| 想起 | 本文を閉じて、2 つの値入率の式と、売価を決める式を紙に書いてください |
| 生成 | 値入額（売価 − 原価）を返す関数 `markup_amount(price, cost)` を、テストから書いてください |
| 多様 | 原価 1,200 円の商品に、売価値入率 35% の値入をします。売価（1 円未満は切り上げ）を、手で計算してから確かめてください |
| 交互 | 第 1 章の復習です。材料を 400 kg 投入して、製品が 360 kg できました。歩留りはいくつですか |

??? note "解答（先に自分で取り組んでから、開いてください）"

    **想起**: 2.1 の「式とコードの対応」の表と見比べます。

    **生成**: テストと実装の例です。

    ```python
    def markup_amount(price: int, cost: int) -> int:
        return price - cost


    def test_値入額は売価から原価を引いた額() -> None:
        assert markup_amount(800, 600) == 200
    ```

    **多様**: 1,200 × 100 ÷ 65 = 1,846.15… なので、切り上げて 1,847 円です。

    ```python
    def test_多様の解答() -> None:
        assert price_from_cost(1_200, 35) == 1_847
    ```

    **交互**: 360 ÷ 400 = 0.9、つまり 90% です。

    ```python
    def test_交互の解答() -> None:
        assert yield_rate(360, 400) == 0.9
    ```

## 2.7 振り返り

- 予想は当たりましたか。2 つ目の問いで 910 円と答えた人は、どの言葉を取り違えましたか
- `/` と `//` を使い分ける場面を、1 つ書いてください

## 2.8 まとめ

- 2 つの値入率、売価の決め方、2 つの値入率の換算を関数にした
- 金額は `int`、比率は `float` にして、端数の扱い（切り上げ）はテストで固定した
- 比率のテストは `pytest.approx` で比べた

[第 3 章](03-containers-and-jan-code.md) では、リストと辞書、文字列を使って、JAN コードのチェックデジットを計算します。
