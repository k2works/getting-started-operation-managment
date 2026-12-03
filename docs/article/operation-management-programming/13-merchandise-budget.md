---
type: Article
title: "第 13 章: 商品予算計画"
description: "架空の店舗の部門別の売上・粗利益・在庫高から、商品回転率・GMROI・交差比率・相乗積を計算し、基準在庫法と百分率変異法で月初在庫高を、仕入高予算と人時生産性を求める。第 2・3 部の到達チェックつき。"
tags: [article,operation-management-programming,python]
status: draft
generated: { by: claude-code, at: 2026-12-03T00:00:00Z }
---

# 第 13 章: 商品予算計画

## 13.1 この章の地図

店舗の 3 章の最後です。この章では、部門ごとの売上・粗利益・在庫高から、在庫がどれだけ効率よく利益を生んでいるかを測り、来月の在庫と仕入の予算を立てます。新しい Python は出てきません。第 11・12 章の pandas の Series の計算と、これまでの関数・テスト・図の書き方を使い直す、復習の章です。

![部門の交差比率と計画の点](images/ch13-cross-ratio.png)

図は、店舗の 5 部門を、横に 1 か月の **商品回転率**、縦に **粗利益率** をとって点にしたものです。破線は、粗利益率 × 商品回転率（**交差比率**）が 0.5、1.0、2.0 になる曲線で、右上の曲線ほど、在庫から多くの粗利益を生んでいます。bakery は、粗利益率も回転率も高く、交差比率が 2 を超えています。赤い星は、スライダーで動かす計画の点です。

| 項目 | 内容 |
| :--- | :--- |
| 運営管理の題材 | 商品予算計画（予算を立てる順、商品回転率、GMROI、交差比率、相乗積、基準在庫法、百分率変異法、仕入高予算）。人時生産性。仕入の形態（買取・委託・消化） |
| 新しく使う Python | なし（復習） |
| 使い直す | pandas の Series の計算と `idxmax`、関数とエラー、`pytest.mark.parametrize`、matplotlib の `scatter` と `annotate` |
| ファイル | 実装: `lib/chapter13/budget.py`、`lib/chapter13/plot.py`（図）／データ: `data/store_departments.csv`／テスト: `test/chapter13/`（自分で書くときは `practice/chapter13/`） |
| 前提 | [第 2 章](02-data-types-and-markup.md) の値入率、[第 11 章](11-pandas-and-abc-analysis.md) の pandas の Series と構成比 |

### 式とコードの対応

| 運営管理の式 | コードの名前 |
| :--- | :--- |
| 商品回転率 = 売上高 ÷ 平均在庫高（売価） | `stock_turnover` |
| GMROI = 粗利益 ÷ 平均在庫高（原価） | `gmroi` |
| 交差比率 = 粗利益率 × 商品回転率 = 粗利益 ÷ 平均在庫高（売価） | `cross_ratio` |
| 相乗積 = 売上構成比 × 粗利益率 | `margin_contribution` |
| 基準在庫法: 月初在庫高 = 当月売上高予算 + (年間平均在庫高 − 月平均売上高予算) | `basic_stock_method` |
| 百分率変異法: 月初在庫高 = 年間平均在庫高 × 1/2 × (1 + 当月売上高予算 ÷ 月平均売上高予算) | `percentage_variation_method` |
| 仕入高予算 = 売上高予算 + 値下高予算 + 月末在庫高予算 − 月初在庫高 | `purchase_budget` |
| 人時生産性 = 粗利益 ÷ 総労働時間 | `labor_productivity` |

## 13.2 予想する

紙で答えてから、先へ進みます。

1. ある部門の 1 か月の売上が 1,200 万円、粗利益が 300 万円、平均在庫高が売価で 400 万円、原価で 300 万円です。交差比率と GMROI は、それぞれいくつですか
2. 年間平均在庫高 300 万円、月平均売上高予算 100 万円の部門で、当月の売上高予算が 150 万円です。基準在庫法と百分率変異法では、どちらの月初在庫高が大きくなりますか
3. 2 部門の売上構成比が 70% と 30%、粗利益率が 20% と 40% です。店全体の粗利益率は何 % ですか

## 13.3 商品予算計画の考え方

### 予算を立てる順

小売業の商品予算計画は、売上から決めていきます。売る量が決まらないと、持つべき在庫も、仕入れるべき量も決まらないからです。

1. **売上高予算**: 月ごと、部門ごとに、いくら売るか
2. **在庫高予算**: 売上を支えるために、月初にどれだけ在庫を持つか
3. **値下高予算**: 売れ残りの値下げや廃棄で、どれだけ売価が減るか
4. **仕入高予算**: 売上・値下・月末の在庫をまかなうために、いくら仕入れるか
5. **粗利益予算**: 売上と仕入の差として、どれだけの粗利益が残るか

この章では、2 の在庫高予算と、4 の仕入高予算を計算します。在庫も仕入も、売価で数えます。

### 在庫の効率の指標

在庫は、売るために必要ですが、持ちすぎると、お金が棚の上で眠ります。在庫がどれだけ効率よく働いているかを測る指標が、次の 3 つです。平均在庫高は、期首と期末の在庫高の平均などで求めます。

| 指標 | 式 | 意味 |
| :--- | :--- | :--- |
| **商品回転率** | 売上高 ÷ 平均在庫高（売価） | 期間の中で、在庫が何回入れ替わったか |
| **GMROI**（Gross Margin Return On Inventory investment） | 粗利益 ÷ 平均在庫高（**原価**） | 在庫に投じたお金 1 円あたり、どれだけの粗利益を生んだか |
| **交差比率** | 粗利益率 × 商品回転率 = 粗利益 ÷ 平均在庫高（**売価**） | 粗利益率と回転率の両方を、1 つの数で見る |

GMROI と交差比率は、どちらも「粗利益 ÷ 平均在庫高」ですが、分母の在庫高を、GMROI は原価で、交差比率は売価で数えます。原価は売価より小さいので、同じ部門なら、GMROI のほうが大きくなります。GMROI は、次のように分解できます。

$$\text{GMROI} = \frac{\text{粗利益}}{\text{売上高}} \times \frac{\text{売上高}}{\text{平均在庫高（原価）}} = \text{粗利益率} \times \text{売上高在庫高（原価）比率}$$

交差比率も、粗利益率（儲けの厚さ）と商品回転率（売れる速さ）の掛け算です。粗利益率が低くても、回転率が高ければ、同じ交差比率になります。図の曲線は、この「同じ交差比率」を結んだ線です。

### 相乗積

部門の **相乗積** は、売上構成比（第 11 章の構成比）と粗利益率の積です。

$$\text{相乗積} = \frac{\text{部門の売上高}}{\text{店の売上高}} \times \frac{\text{部門の粗利益}}{\text{部門の売上高}} = \frac{\text{部門の粗利益}}{\text{店の売上高}}$$

全部門の相乗積を足すと、店全体の粗利益率になります。相乗積の大きい部門ほど、店の粗利益率を支えています。粗利益率の高い部門の売上構成比を上げると、店全体の粗利益率が上がります。

### 月初在庫高の 2 つの決め方

在庫高予算は、月ごとの売上の波に合わせて、月初の在庫高を決めます。

- **基準在庫法**: 当月の売上高予算に、余分の在庫（年間平均在庫高 − 月平均売上高予算）を足します。売上が動いた分だけ、在庫も同じ額だけ動きます。在庫を多めに持つ必要のある、**商品回転率の低い**（年 6 回以下の）商品に向きます
- **百分率変異法**: 年間平均在庫高を、売上の変動の **割合の半分** だけ動かします。当月の売上が平均の 1.2 倍（20% 増）なら、在庫は 10% 増やします。売上の波ほどには在庫を動かさないので、**商品回転率の高い**（年 6 回以上の）商品に向きます

どちらも、当月の売上高予算が月平均とちょうど同じなら、月初在庫高は年間平均在庫高になります。

### 仕入と人時生産性

仕入高予算は、月の中で出ていく分（売上と値下）と、月末に残しておきたい分（月末在庫高）を足し、月初にすでにある分（月初在庫高）を引いた額です。

仕入には、いくつかの形態があります。**買取仕入** は、店が商品を買い取り、売れ残りの損も店が負います。**委託仕入** は、商品の持ち主は仕入先のままで、売れた分だけ手数料を受け取ります。**消化仕入**（売上仕入）は、売れた時点で仕入れたことにする形で、百貨店などで使われます。委託仕入や消化仕入では、店は在庫の損を負いにくい代わりに、粗利益率は低くなりがちです。

店の人手の効率は、**人時生産性**（従業員 1 人が 1 時間あたりに生んだ粗利益）で測ります。総労働時間は、パートタイマーも含めた全員の労働時間の合計です。

## 13.4 プログラミング

### Red と Green: 在庫の効率の指標

部門ごとの値は、第 11 章と同じく、部門を行の名前にした Series で受け取ります。Series どうしの割り算は、同じ名前の行どうしで計算されます。

`practice/chapter13/` を作り、`practice/chapter13/test_budget.py` にテストを書きます。2 つの部門 a と b の、手で計算できる値を使います。

<!-- replay: imports practice/chapter13/test_budget.py -->
```python
from collections.abc import Callable

import pandas as pd
import pytest

from practice.chapter13.budget import cross_ratio, gmroi, stock_turnover

SALES = pd.Series({"a": 600, "b": 400})
GROSS_PROFIT = pd.Series({"a": 120, "b": 160})
INVENTORY_RETAIL = pd.Series({"a": 200, "b": 400})
INVENTORY_COST = pd.Series({"a": 150, "b": 320})
```

<!-- replay: add practice/chapter13/test_budget.py -->
```python
def test_商品回転率は売上を平均在庫高の売価で割る() -> None:
    turnover = stock_turnover(SALES, INVENTORY_RETAIL)
    assert turnover.to_dict() == pytest.approx({"a": 3, "b": 1})


def test_GMROIは粗利益を平均在庫高の原価で割る() -> None:
    result = gmroi(GROSS_PROFIT, INVENTORY_COST)
    assert result.to_dict() == pytest.approx({"a": 0.8, "b": 0.5})


def test_交差比率は粗利益率と商品回転率の積() -> None:
    # a: 粗利益率 120 ÷ 600 = 0.2、商品回転率 3
    result = cross_ratio(GROSS_PROFIT, INVENTORY_RETAIL)
    assert result.to_dict() == pytest.approx({"a": 0.2 * 3, "b": 0.4 * 1})


@pytest.mark.parametrize("calculate", [stock_turnover, gmroi, cross_ratio])
def test_在庫高に0以下があれば割らない(
    calculate: Callable[[pd.Series, pd.Series], pd.Series],
) -> None:
    with pytest.raises(ValueError, match="在庫高"):
        calculate(SALES, pd.Series({"a": 200, "b": 0}))
```

- `pytest.approx` は、辞書の値も、1 つずつ近いかで比べます
- 3 つの関数は、どれも「何かを在庫高で割る」ので、在庫高が 0 以下ならエラーにするテストを、`parametrize` で関数ごとに 1 回ずつ流します。`Callable[[pd.Series, pd.Series], pd.Series]` は、「Series を 2 つ受け取って Series を返す関数」という型です

<!-- replay: run -->
```text
ModuleNotFoundError: No module named 'practice.chapter13.budget'
```

`practice/chapter13/budget.py` に書きます。

<!-- replay: set practice/chapter13/budget.py -->
```python
"""商品予算計画。在庫の効率の指標、月初在庫高、仕入高予算、人時生産性。"""

import pandas as pd


def _check_inventory(inventory: pd.Series) -> None:
    if (inventory <= 0).any():
        raise ValueError("在庫高は正でなければならない")


def stock_turnover(sales: pd.Series, inventory_retail: pd.Series) -> pd.Series:
    """部門ごとの商品回転率 = 売上高 ÷ 平均在庫高（売価）。"""
    _check_inventory(inventory_retail)
    return sales / inventory_retail


def gmroi(gross_profit: pd.Series, inventory_cost: pd.Series) -> pd.Series:
    """部門ごとの GMROI = 粗利益 ÷ 平均在庫高（原価）。"""
    _check_inventory(inventory_cost)
    return gross_profit / inventory_cost


def cross_ratio(gross_profit: pd.Series, inventory_retail: pd.Series) -> pd.Series:
    """部門ごとの交差比率 = 粗利益率 × 商品回転率 = 粗利益 ÷ 平均在庫高（売価）。"""
    _check_inventory(inventory_retail)
    return gross_profit / inventory_retail
```

- 在庫高の確かめは、3 つの関数で同じなので、`_check_inventory` にまとめます。名前の先頭の `_` は、モジュールの中だけで使う関数の印です（第 6 章）
- `cross_ratio` は、粗利益率（粗利益 ÷ 売上高）と商品回転率（売上高 ÷ 平均在庫高）を掛けると、売上高が約分されて、粗利益 ÷ 平均在庫高（売価）になることを使っています

<!-- replay: run -->
```text
6 passed
```

### 相乗積

<!-- replay: imports practice/chapter13/test_budget.py -->
```python
from collections.abc import Callable

import pandas as pd
import pytest

from practice.chapter13.budget import (
    cross_ratio,
    gmroi,
    margin_contribution,
    stock_turnover,
)
```

<!-- replay: add practice/chapter13/test_budget.py -->
```python
def test_相乗積は売上構成比と粗利益率の積() -> None:
    # a: 構成比 0.6 × 粗利益率 0.2、b: 構成比 0.4 × 粗利益率 0.4
    contribution = margin_contribution(SALES, GROSS_PROFIT)
    assert contribution.to_dict() == pytest.approx({"a": 0.12, "b": 0.16})


def test_相乗積の合計は全体の粗利益率() -> None:
    contribution = margin_contribution(SALES, GROSS_PROFIT)
    assert contribution.sum() == pytest.approx(280 / 1000)
```

<!-- replay: run -->
```text
ImportError: cannot import name 'margin_contribution'
```

<!-- replay: add practice/chapter13/budget.py -->
```python
def margin_contribution(sales: pd.Series, gross_profit: pd.Series) -> pd.Series:
    """相乗積 = 売上構成比 × 粗利益率。合計すると、全体の粗利益率になる。"""
    return sales / sales.sum() * (gross_profit / sales)
```

式のとおり、売上構成比と粗利益率を掛けています。約分すると `gross_profit / sales.sum()` ですが、相乗積の意味が見えるように、2 つの比の積のまま書きます。

<!-- replay: run -->
```text
8 passed
```

### 月初在庫高、仕入高予算、人時生産性

ここからは、1 つの部門の 1 か月の予算なので、Series ではなく、1 つの数を受け取ります。

<!-- replay: imports practice/chapter13/test_budget.py -->
```python
from collections.abc import Callable

import pandas as pd
import pytest

from practice.chapter13.budget import (
    basic_stock_method,
    cross_ratio,
    gmroi,
    labor_productivity,
    margin_contribution,
    percentage_variation_method,
    purchase_budget,
    stock_turnover,
)
```

<!-- replay: add practice/chapter13/test_budget.py -->
```python
def test_基準在庫法は当月の売上に余分の在庫を足す() -> None:
    # 120 + (300 - 100)
    assert basic_stock_method(120, 300, 100) == pytest.approx(320)


def test_百分率変異法は平均在庫高を売上の変動の半分だけ動かす() -> None:
    # 300 × 1/2 × (1 + 120 ÷ 100)
    assert percentage_variation_method(120, 300, 100) == pytest.approx(330)


@pytest.mark.parametrize("method", [basic_stock_method, percentage_variation_method])
def test_平均どおりの月は月初在庫高が年間平均在庫高になる(
    method: Callable[[float, float, float], float],
) -> None:
    assert method(100, 300, 100) == pytest.approx(300)


@pytest.mark.parametrize("method", [basic_stock_method, percentage_variation_method])
def test_月平均売上高は正でなければならない(
    method: Callable[[float, float, float], float],
) -> None:
    with pytest.raises(ValueError, match="月平均売上高"):
        method(100, 300, 0)


def test_仕入高予算は売上と値下と月末在庫から月初在庫を引く() -> None:
    assert purchase_budget(1000, 400, 300, markdown=50) == pytest.approx(1150)
    assert purchase_budget(1000, 400, 300) == pytest.approx(1100)


def test_人時生産性は粗利益を総労働時間で割る() -> None:
    assert labor_productivity(60_000, 40) == pytest.approx(1500)


def test_総労働時間は正でなければならない() -> None:
    with pytest.raises(ValueError, match="労働時間"):
        labor_productivity(60_000, 0)
```

- 当月の売上 120 は、月平均 100 の 1.2 倍です。基準在庫法は在庫を 20 増やして 320、百分率変異法は年間平均在庫高 300 を 10% 増やして 330 にします
- 2 つの方法が、平均どおりの月に同じ答えになることを、`parametrize` で 1 つのテストにします
- 値下高予算は、ない月もあるので、省略できる引数にします

<!-- replay: run -->
```text
ImportError: cannot import name 'basic_stock_method'
```

<!-- replay: add practice/chapter13/budget.py -->
```python
def _check_monthly_average(monthly_average_sales: float) -> None:
    if monthly_average_sales <= 0:
        raise ValueError("月平均売上高は正でなければならない")


def basic_stock_method(
    month_sales: float, annual_average_inventory: float, monthly_average_sales: float
) -> float:
    """基準在庫法の月初在庫高 = 当月売上高 + (年間平均在庫高 − 月平均売上高)。"""
    _check_monthly_average(monthly_average_sales)
    return month_sales + (annual_average_inventory - monthly_average_sales)


def percentage_variation_method(
    month_sales: float, annual_average_inventory: float, monthly_average_sales: float
) -> float:
    """百分率変異法の月初在庫高 = 年間平均在庫高 × 1/2 × (1 + 当月 ÷ 月平均)。"""
    _check_monthly_average(monthly_average_sales)
    ratio = month_sales / monthly_average_sales
    return annual_average_inventory * (1 + ratio) / 2


def purchase_budget(
    sales: float, end_inventory: float, start_inventory: float, markdown: float = 0
) -> float:
    """仕入高予算 = 売上高予算 + 値下高予算 + 月末在庫高 − 月初在庫高（売価）。"""
    return sales + markdown + end_inventory - start_inventory


def labor_productivity(gross_profit: float, labor_hours: float) -> float:
    """人時生産性 = 粗利益 ÷ 総労働時間。"""
    if labor_hours <= 0:
        raise ValueError("総労働時間は正でなければならない")
    return gross_profit / labor_hours
```

- 百分率変異法は、売上の比 `ratio` を先に求め、「1 と比の平均」を年間平均在庫高に掛けます。`(1 + ratio) / 2` は、式の 1/2 × (1 + 比) と同じです
- 引数が多い関数は、`def` の行を括弧の中で折り返します

<!-- replay: run -->
```text
17 passed
```

### 店舗の部門の表

完成形の `lib/chapter13/budget.py` には、部門別の表を読み込む関数と、指標をまとめて計算する関数があります。

```python
def load_departments() -> pd.DataFrame:
    """架空の店舗の、2025 年 11 月の部門別の売上・粗利益・平均在庫高（売価と原価）。"""
    return pd.read_csv(DEPARTMENTS_PATH, index_col="department")


def department_indicators(departments: pd.DataFrame) -> pd.DataFrame:
    """部門ごとの粗利益率・商品回転率・交差比率・GMROI・相乗積の表。"""
    sales = departments["sales"]
    profit = departments["gross_profit"]
    retail = departments["inventory_retail"]
    return pd.DataFrame(
        {
            "margin_rate": profit / sales,
            "turnover": stock_turnover(sales, retail),
            "cross_ratio": cross_ratio(profit, retail),
            "gmroi": gmroi(profit, departments["inventory_cost"]),
            "contribution": margin_contribution(sales, profit),
        }
    )
```

`department_indicators` は、この章の関数を、部門の列に使い回しているだけです。粗利益率だけは、1 行の割り算なので、その場で計算しています。店舗の 5 部門では、次のとおりです。

| 部門 | 粗利益率 | 商品回転率（1 か月） | 交差比率 | GMROI | 相乗積 |
| :--- | ---: | ---: | ---: | ---: | ---: |
| produce | 36.8% | 4.0 | 1.47 | 2.33 | 0.043 |
| dairy | 26.6% | 3.0 | 0.80 | 1.09 | 0.088 |
| bakery | 41.2% | 5.0 | 2.06 | 3.50 | 0.100 |
| drinks | 36.6% | 1.5 | 0.55 | 0.87 | 0.071 |
| snacks | 34.5% | 1.2 | 0.41 | 0.63 | 0.040 |

dairy は、粗利益率が最も低いものの、売上が最も多いので、相乗積は bakery に次いで 2 番目です。相乗積の合計 0.342 が、店全体の粗利益率 34.2% です。1 か月の回転率なので、年に直すと 12 倍で、どの部門も年 6 回を超えます。この店の月初在庫高は、百分率変異法で決めるのが向いています。

### 図

`lib/chapter13/plot.py` の `plot_cross_ratio(margin_percent, turnover)` は、`department_indicators` の表から部門の点を打ち、`annotate` で部門の名前を添えます。交差比率が `level` になる曲線は、回転率 `x` に対する粗利益率 `level / x` で、`np.linspace` の 100 点で引きます。計画の点は、赤い星です。

図のテスト（`test/chapter13/test_plot.py`）は、部門の点の位置と名前、曲線の上で「回転率 × 粗利益率」が一定であること、計画の点と題名の交差比率を確かめます。

### Refactor

指標の 3 つの関数は、在庫高の確かめを `_check_inventory` に、月初在庫高の 2 つの関数は、月平均の確かめを `_check_monthly_average` にまとめています。部門の表は、その関数を列に使い回して作るので、式は 1 か所にしかありません。完成形のテストには、自分で書いたものに、店舗の部門の表の読み込みと指標のテストと、境界の値（1 未満の在庫高・月平均・労働時間）と小数の結果のテストと、図のテストを足しています。

```bash
uv run pytest test/chapter13
```

```text
28 passed
```

### 予想の答え合わせ

次の内容を `practice/chapter13/answer.py` に保存して、`uv run python -m practice.chapter13.answer` で実行します。

```python
import pandas as pd

from lib.chapter13.budget import (
    basic_stock_method,
    cross_ratio,
    gmroi,
    margin_contribution,
    percentage_variation_method,
)

profit = pd.Series({"X": 300})
print(f"交差比率 {cross_ratio(profit, pd.Series({'X': 400}))['X']:.2f}")
print(f"GMROI {gmroi(profit, pd.Series({'X': 300}))['X']:.2f}")
print(f"基準在庫法 {basic_stock_method(150, 300, 100):.0f}")
print(f"百分率変異法 {percentage_variation_method(150, 300, 100):.0f}")
share = pd.Series({"p": 70, "q": 30})
total = margin_contribution(share, pd.Series({"p": 14, "q": 12})).sum()
print(f"全体の粗利益率 {total:.2f}")
```

```text
交差比率 0.75
GMROI 1.00
基準在庫法 350
百分率変異法 375
全体の粗利益率 0.26
```

- 1 つ目の問い: 交差比率は 300 ÷ 400 = **0.75**（粗利益率 25% × 回転率 3）、GMROI は 300 ÷ 300 = **1.0** です。分母が原価の GMROI のほうが大きくなります
- 2 つ目の問い: **百分率変異法** です。基準在庫法は 150 + (300 − 100) = 350、百分率変異法は 300 × 1/2 × (1 + 1.5) = 375 です。年間平均在庫高が月平均売上高の 3 倍あるので、その 25%（75）を足す百分率変異法のほうが、売上の増分 50 を足す基準在庫法より大きくなります
- 3 つ目の問い: 0.7 × 0.2 + 0.3 × 0.4 = **26%** です。売上 100 のうち 70 と 30 の部門の粗利益を 14 と 12 として、相乗積を足しています

### ノートブックで試す

`notebooks/ch13_merchandise_budget.ipynb` を開き（起動は `uv run jupyter lab --notebook-dir notebooks`）、Run All Cells で実行します。計画の粗利益率と商品回転率をスライダーで動かします。初期値（30%、3.0 回）の交差比率は 0.90 です。粗利益率を 15% に下げても、回転率を 6.0 回に上げれば、交差比率は同じ 0.90 になります。

## 13.5 規則で言うと

1. **予算は、売上から決める。** 在庫も仕入も、売上をまかなうための量として、あとから決まる
2. **在庫の効率は、儲けの厚さと売れる速さの掛け算で見る。** どちらか 1 つでは、部門を比べられない
3. **同じ式は 1 か所に書き、表の列にも 1 つの数にも使い回す**

| 混同しやすい点 | 違い（コードで言うと） |
| :--- | :--- |
| GMROI と交差比率 | どちらも粗利益 ÷ 平均在庫高です。`gmroi` は在庫高を原価（`inventory_cost`）、`cross_ratio` は売価（`inventory_retail`）で受け取ります |
| 基準在庫法と百分率変異法 | `basic_stock_method` は売上の差の額を足し、`percentage_variation_method` は売上の比の半分だけ在庫を動かします。回転率の低い商品に前者、高い商品に後者を使います |
| 相乗積と粗利益率 | 相乗積は部門の粗利益を **店の** 売上で割り、粗利益率は **部門の** 売上で割ります。相乗積の合計が店全体の粗利益率です |
| 月初在庫高と月末在庫高 | 仕入高予算 `purchase_budget` では、月末在庫高を足し、月初在庫高を引きます。今月の月末在庫高は、来月の月初在庫高です |
| 商品回転率の期間 | 店舗のデータは 1 か月分なので、`turnover` は 1 か月の回数です。年 6 回の目安と比べるときは、12 倍します |

**このモデルが成り立たない場面**: 平均在庫高を 1 つの数にすると、月の中の在庫の増減（月末だけ多い、など）は見えません。GMROI や交差比率の高い部門でも、品切れで売り逃していれば、在庫を減らしすぎています。基準在庫法と百分率変異法の「年 6 回」は目安で、決まった境ではありません。人時生産性は粗利益で測るので、粗利益率の高い部門の人ほど、高く出ます。

## 13.6 練習問題

| 種類 | 問題 |
| :--- | :--- |
| 想起 | 本文を閉じて、商品予算計画を立てる 5 つの順と、基準在庫法・百分率変異法の式を、紙に書いてください |
| 生成 | 年間の商品回転率が 6 回以下なら基準在庫法、6 回を超えるなら百分率変異法で月初在庫高を返す関数 `beginning_stock(month_sales, annual_average_inventory, monthly_average_sales, annual_turnover)` を、テストから書いてください |
| 多様 | 店舗の bakery の GMROI を、手で計算してから確かめてください。粗利益は 14,950 円、平均在庫高は原価で 4,276 円です |
| 交互 | 第 12 章の復習です。レシート 200 枚のうち、X が載ったものが 50 枚、Y が 80 枚、両方が 30 枚のとき、「X を買った客は Y も買う」のリフト値はいくつですか |

??? note "解答（先に自分で取り組んでから、開いてください）"

    **想起**: 売上高予算 → 在庫高予算 → 値下高予算 → 仕入高予算 → 粗利益予算 です。式は 13.1 の「式とコードの対応」と見比べます。

    **生成**: 回転率で 2 つの関数を選びます。6 回ちょうどは、基準在庫法にしています。

    ```python
    def beginning_stock(
        month_sales: float,
        annual_average_inventory: float,
        monthly_average_sales: float,
        annual_turnover: float,
    ) -> float:
        method = (
            basic_stock_method if annual_turnover <= 6 else percentage_variation_method
        )
        return method(month_sales, annual_average_inventory, monthly_average_sales)


    def test_回転率で月初在庫高の決め方を選ぶ() -> None:
        assert beginning_stock(120, 300, 100, annual_turnover=6) == pytest.approx(320)
        assert beginning_stock(120, 300, 100, annual_turnover=12) == pytest.approx(330)
    ```

    **多様**: 14,950 ÷ 4,276 = 3.496… です。

    ```python
    def test_多様の解答() -> None:
        table = department_indicators(load_departments())
        assert table.loc["bakery", "gmroi"] == pytest.approx(3.496, abs=1e-3)
    ```

    **交互**: 信頼度 30 ÷ 50 = 0.6、Y の割合 80 ÷ 200 = 0.4 なので、0.6 ÷ 0.4 = 1.5 です。

    ```python
    def test_交互の解答() -> None:
        baskets = pd.DataFrame(
            {
                "X": [True] * 50 + [False] * 150,
                "Y": [True] * 30 + [False] * 20 + [True] * 50 + [False] * 100,
            }
        )
        assert basket_metrics(baskets, "X", "Y")["lift"] == pytest.approx(1.5)
    ```

### 到達チェック

第 2 部と第 3 部の終わりです。ノートを閉じて、白紙に書き出してください。書けなかった項目は、該当する章に戻ります。

1. 定量発注方式と定期発注方式の違い（発注の時期と量、向く品目）と、発注点の式、定期発注の発注量の式（[第 7 章](07-plotting-and-inventory.md)）
2. 経済的発注量（EOQ）の式（[第 7 章](07-plotting-and-inventory.md)）
3. 指数平滑法の式（[第 9 章](09-numpy-and-demand-forecast.md)）
4. X̄-R 管理図の限界線の式（[第 10 章](10-scipy-and-quality-control.md)）
5. ABC 分析の 4 つの手順（[第 11 章](11-pandas-and-abc-analysis.md)）
6. GMROI と交差比率の、粗利益率を使った分解（この章）

??? note "解答（到達チェック）"

    1. 定量発注は、在庫が発注点まで減ったときに、毎回同じ量を発注し、単価が低く需要が安定した品目に向きます。定期発注は、決まった間隔で、毎回量を計算して発注し、単価が高い、需要が変わりやすい品目に向きます。発注点 = 調達期間の需要 + 安全在庫、定期発注の発注量 = (発注間隔 + 調達期間) の需要 + 安全在庫 − 有効在庫
    2. Q = √(2DS ÷ H)（D は年間の需要量、S は 1 回の発注費、H は 1 個あたりの年間の保管費）
    3. 次期の予測値 = 今期の予測値 + α × (今期の実績値 − 今期の予測値)
    4. X̄ 管理図は、中心線 X̿ と、X̿ ± A<sub>2</sub>R̄。R 管理図は、中心線 R̄ と、上の限界 D<sub>4</sub>R̄、下の限界 D<sub>3</sub>R̄
    5. 売上の多い順に並べる → 構成比を求める → 累積構成比を求める → 境界で A・B・C に分ける
    6. GMROI = 粗利益率 × 売上高 ÷ 平均在庫高（原価）。交差比率 = 粗利益率 × 商品回転率（売上高 ÷ 平均在庫高（売価））

## 13.7 振り返り

- 予想は当たりましたか。2 つ目の問いで、基準在庫法のほうが大きいと考えた人は、百分率変異法の「平均在庫高の何 % を動かすか」を見直してください
- 第 2・3 部で、一番役に立ちそうな Python の道具はどれでしたか

## 13.8 まとめ

- 部門ごとの商品回転率・GMROI・交差比率・相乗積を、pandas の Series の計算で求め、部門を比べた
- 基準在庫法と百分率変異法で月初在庫高を決め、仕入高予算と人時生産性を求めた
- 新しい道具を使わず、関数・テスト・図・表の計算の組み合わせで、予算の計算ができた

第 3 部はここまでです。第 4 部の第 14 章では、作業のつながりをグラフで表し、PERT でクリティカルパスを求めます。
