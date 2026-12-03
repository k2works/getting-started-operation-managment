---
type: Article
title: "第 9 章: NumPy と需要予測"
description: "架空の工場の 24 か月の需要の実績から、移動平均・加重移動平均・指数平滑法・最小二乗法で次の月を予測し、流動数曲線で仕掛の数を数える。NumPy の配列の計算を使う。"
tags: [article,operation-management-programming,python]
status: draft
generated: { by: claude-code, at: 2026-12-03T00:00:00Z }
---

# 第 9 章: NumPy と需要予測

## 9.1 この章の地図

第 7・8 章では、1 日の需要の平均を、決まった数として与えました。実際には、その平均そのものを、過去の実績から **予測** しなければなりません。この章では、架空の工場の製品 A の、24 か月分の需要の実績を読み込み、4 つの方法で 25 か月目を予測します。たくさんの数をまとめて計算するために、**NumPy** の配列を使います。

![製品 A の需要と 2 つの予測](images/ch09-demand-forecast.png)

図の青い線が、製品 A の月ごとの需要の実績（Actual）です。破線（Smoothing）は指数平滑法、点線（Moving avg）は直近 3 か月の移動平均の予測です。どちらの予測も、実績の上がり下がりを、少し遅れてなぞります。13 か月目から需要が急に増えると、予測は数か月かけて追いつきます。題名の MAD は、予測の外れの大きさの平均です。

| 項目 | 内容 |
| :--- | :--- |
| 運営管理の題材 | 需要予測（単純移動平均、加重移動平均、指数平滑法）、回帰分析（最小二乗法、単回帰と重回帰）、予測の誤差、流動数分析と流動数曲線、生産統制（進捗管理・現品管理・余力管理）、散布図 |
| 新しく使う Python | NumPy（配列、`np.convolve`、`np.cumsum`）、`csv.DictReader` |
| あわせて出てくる | `pathlib.Path`、`math.isclose`、matplotlib の `scatter` |
| ファイル | 実装: `lib/chapter09/forecast.py`、`lib/chapter09/plot.py`（図）／データ: `data/factory_demand.csv`／テスト: `test/chapter09/`（自分で書くときは `practice/chapter09/`） |
| 前提 | [第 7 章](07-plotting-and-inventory.md) の図の描き方。[第 8 章](08-random-and-safety-stock.md) の、ばらつきと標準偏差 |

### 式とコードの対応

| 運営管理の式・手順 | コードの名前 |
| :--- | :--- |
| 移動平均: 直近 n 期の実績の平均を、次の期の予測にする | `moving_average` |
| 加重移動平均: 直近 n 期の実績に重みを掛けて足す（重みの合計は 1） | `weighted_moving_average` |
| 指数平滑法: 次の予測 = 前の予測 + α ×（実績 − 前の予測） | `exponential_smoothing` |
| 最小二乗法: 直線 y = a + b × 期 を、誤差の 2 乗の和が最も小さくなるように引く | `linear_trend` |
| 平均絶対偏差（MAD）: 予測の誤差の大きさの平均 | `mean_absolute_deviation` |
| 流動数曲線: 受入の累計と払出の累計。その差が仕掛の数 | `cumulative_flow` |

### この章から使う共通データ

`data/factory_demand.csv` は、架空の工場の 3 つの製品（A・B・C）の、2024 年 1 月から 2025 年 12 月までの月別の需要です。製品 A は増える傾向、B はほぼ横ばい、C は減る傾向を持たせています。同じ `data/` の `factory_inspection.csv`（部品の寸法の検査の記録）は、第 10 章で使います。

## 9.2 予想する

紙で答えてから、先へ進みます。4 か月の需要の実績が 100、120、110、130 個でした。

1. 直近 3 か月の移動平均で、5 か月目の需要を予測すると、何個ですか
2. 指数平滑法で、前の月の予測が 100 個、実績が 120 個でした。平滑化定数 α が 0.2 のとき、次の月の予測は何個ですか。α が 0.8 なら何個ですか
3. 需要が急に増えたとき、早く追いつく予測は、α が 0.1 と 0.9 のどちらですか

## 9.3 需要予測の考え方

### 移動平均と加重移動平均

**移動平均法** は、直近の n 期の実績の平均を、次の期の予測にします。期が 1 つ進むごとに、いちばん古い実績を外し、新しい実績を入れるので、「移動」平均と呼びます。n を大きくすると、偶然の上がり下がりはならされますが、本当の変化に追いつくのが遅れます。

**加重移動平均法** は、新しい実績ほど大きな重みを掛けて足します。たとえば、直近 3 期に古い順に 0.2、0.3、0.5 の重みを掛けます。重みの合計を 1 にするので、全部の実績が同じなら、予測もその値になります。重みがすべて等しい（3 期なら 1/3 ずつ）ときは、移動平均と同じです。

### 指数平滑法

**指数平滑法** は、前の期の予測を、外れた分の α 倍だけ直します。

$$F_{t+1} = F_t + \alpha (A_t - F_t)$$

F は予測、A は実績、α は **平滑化定数** で、0 以上 1 以下の数です。式を書き直すと F<sub>t+1</sub> = α A<sub>t</sub> +（1 − α）F<sub>t</sub> で、前の期の実績と予測を、α と 1 − α の割合で混ぜています。前の予測の中にもその前の実績が混ざっているので、古い実績ほど、重みが（1 − α）倍ずつ指数的に小さくなって効きます。

| α | 予測の動き |
| :--- | :--- |
| 0 に近い | 前の予測をほとんど変えない。ならす力は強いが、変化への追随は遅い |
| 1 に近い | ほぼ前の期の実績そのものになる。変化にすぐ追いつくが、偶然の上がり下がりにも振り回される |

使うのに要るのは、前の期の予測と実績と α の 3 つだけです。最初の期の予測（初期値）は、この章では 1 か月目の実績にします。

### 最小二乗法と回帰分析

需要がはっきり増えていく（または減っていく）ときは、移動平均も指数平滑法も、遅れて追いかけ続けます。そこで、期を x、需要を y として、データに最もよく合う直線 y = a + b x を引き、その直線を先へ延ばして予測します。各期の「実績 − 直線の値」の 2 乗の和が最も小さくなる a と b を選ぶのが **最小二乗法** です。

$$b = \frac{\sum (x - \bar{x})(y - \bar{y})}{\sum (x - \bar{x})^2}, \qquad a = \bar{y} - b \bar{x}$$

1 つの x（ここでは期）で y を説明するのが **単回帰分析**、気温や価格など複数の x で説明するのが **重回帰分析** です。この章では、単回帰だけをコードにします。

x と y の組を点として打った図が **散布図** で、QC 7 つ道具の 1 つです。点が右上がりに並べば、x が大きいほど y も大きい関係（正の相関）があります。

![製品 A の需要の散布図と最小二乗法の直線](images/ch09-demand-trend.png)

製品 A では、1 か月あたり約 6.9 個ずつ増える直線になりました。点は直線のまわりに散らばっていて、直線だけで毎月の需要が決まるわけではありません。

### 予測の誤差

どの方法が合うかは、過去の実績に当てはめて、外れの大きさで比べます。各期の「実績 − 予測」の絶対値の平均を **平均絶対偏差（MAD）** と呼びます。比べるときは、どの方法も予測を出せる、同じ期間で比べます。

### 流動数曲線と生産統制

工程に入った数（受入）と、出ていった数（払出）を、それぞれ期の初めから足していった **累計** を、同じ図に描いたものが **流動数曲線** です。ある期の 2 本の線の縦の差が、その時点で工程の中にある **仕掛品の数** になり、横の差がおおよその **滞留時間** になります。仕掛の数と滞留時間を調べる分析を **流動数分析** と呼びます。

流動数曲線は、計画どおりに進んでいるかを見る **進捗管理** にも使います。計画の累計の線と、実績の累計の線を重ね、実績が下にあれば遅れです。生産統制には、ほかに、仕掛品や材料が、どこに何個あるかを押さえる **現品管理** と、人や機械に、あとどれだけ仕事を入れられるかを見る **余力管理** があります。余力管理は第 15 章でコードにします。

## 9.4 プログラミング

### NumPy の配列

```text
>>> import numpy as np
>>> demand = np.array([100, 120, 110, 130])
>>> demand.dtype, demand.shape
(dtype('int64'), (4,))
>>> demand * 2
array([200, 240, 220, 260])
>>> demand - 100
array([ 0, 20, 10, 30])
>>> demand.mean()
np.float64(115.0)
>>> np.cumsum(demand)
array([100, 220, 330, 460])
>>> demand > 110
array([False,  True, False,  True])
>>> (demand > 110).any()
np.True_
>>> demand.tolist()
[100, 120, 110, 130]
>>> [100, 120] * 2
[100, 120, 100, 120]
```

- `np.array` は、リストから **配列** を作ります。`dtype` は要素の型（`int64` は 64 ビットの整数）、`shape` は形（ここでは 4 個の 1 列）です
- 配列に数を掛けたり引いたりすると、**全部の要素** に同じ計算をします。リストの `* 2` は「並びを 2 回繰り返す」なので、意味が違います
- `mean`（平均）、`np.cumsum`（累計）、比べた結果の配列の `any`（1 つでも `True` があるか）など、for 文を書かずに、配列全体の計算ができます
- `tolist()` は、配列を、Python のリストに戻します。テストで値を比べるときに使います

### 畳み込み（`np.convolve`）で移動平均を求める

```text
>>> np.convolve(demand, np.ones(2) / 2, mode="valid")
array([110., 115., 120.])
```

`np.convolve(値, 重み, mode="valid")` は、重みを値の上で 1 つずつずらしながら、重なった部分の「値 × 重み」を足した並びを返します。重みを `[0.5, 0.5]` にすると、隣り合う 2 つの平均（(100 + 120) / 2 = 110、…）になります。`mode="valid"` は、重みが値からはみ出さない位置だけを計算する指定です。`np.convolve` は、重みを **逆の順に** 掛けます。等しい重みなら気にしなくてかまいませんが、加重移動平均では、重みを逆にして渡します。

### Red と Green: 移動平均と加重移動平均

`practice/chapter09/` を作り（`mkdir practice/chapter09`）、`practice/chapter09/test_forecast.py` にテストを書きます。

<!-- replay: imports practice/chapter09/test_forecast.py -->
```python
import pytest

from practice.chapter09.forecast import moving_average, weighted_moving_average

DEMAND = [100, 120, 110, 130]
```

<!-- replay: add practice/chapter09/test_forecast.py -->
```python
def test_移動平均は直近の期の平均を次の期の予測にする() -> None:
    # 3 期目の予測は (100 + 120) / 2、…、5 期目の予測は (110 + 130) / 2
    assert moving_average(DEMAND, 2).tolist() == [110, 115, 120]


def test_期間が実績の数と同じなら予測は1つ() -> None:
    assert moving_average(DEMAND, 4).tolist() == [115]


def test_割り切れない移動平均は小数になる() -> None:
    assert moving_average(DEMAND, 3).tolist() == pytest.approx([110, 120])
    assert moving_average([1, 2], 2).tolist() == [1.5]


@pytest.mark.parametrize("window", [0, 5])
def test_移動平均の期間は1以上で実績の数以下(window: int) -> None:
    with pytest.raises(ValueError, match="期間は 1 以上"):
        moving_average(DEMAND, window)


def test_加重移動平均は新しい期ほど重く見る() -> None:
    # 重みは古い順。4 期目の予測は 0.2 × 100 + 0.3 × 120 + 0.5 × 110 = 111
    forecasts = weighted_moving_average(DEMAND, [0.2, 0.3, 0.5])
    assert forecasts.tolist() == pytest.approx([111, 122])


def test_重みが等しければ加重移動平均は移動平均と同じ() -> None:
    same = weighted_moving_average(DEMAND, [0.5, 0.5])
    assert same.tolist() == pytest.approx(moving_average(DEMAND, 2).tolist())


@pytest.mark.parametrize("weights", [[0.5, 0.4], [0.6, 0.6], [1.2, -0.2]])
def test_重みは0以上で合計が1(weights: list[float]) -> None:
    with pytest.raises(ValueError, match="重み"):
        weighted_moving_average(DEMAND, weights)
```

- 予測の並びの最後が、まだ実績のない次の期の予測です。4 期の実績から期間 2 の移動平均を取ると、3 期目・4 期目・5 期目の予測の 3 つになります
- (110 + 130 + 120) / 3 のような割り算は、小数の誤差で 119.99999999999999 になることがあります。割り切れない計算は `pytest.approx` で比べます
- 3 つ目の重みのテスト `[1.2, -0.2]` は、合計は 1 でも、負の重みを含む例です

<!-- replay: run -->
```text
ModuleNotFoundError: No module named 'practice.chapter09.forecast'
```

`practice/chapter09/forecast.py` に書きます。

<!-- replay: set practice/chapter09/forecast.py -->
```python
"""需要予測。移動平均・加重移動平均・指数平滑法・最小二乗法と、流動数曲線。"""

import math

import numpy as np


def moving_average(values: list[int], window: int) -> np.ndarray:
    """直近 window 期の平均を、次の期の予測にする。並びの最後が、次の期の予測。"""
    if not 1 <= window <= len(values):
        raise ValueError("期間は 1 以上、実績の数以下でなければならない")
    return np.convolve(values, np.ones(window) / window, mode="valid")


def weighted_moving_average(values: list[int], weights: list[float]) -> np.ndarray:
    """直近の期に重みを掛けて足し、次の期の予測にする。重みは古い順に並べる。"""
    if any(w < 0 for w in weights) or not math.isclose(sum(weights), 1):
        raise ValueError("重みは 0 以上で、合計を 1 にしなければならない")
    # convolve は重みを逆の順に掛けるので、新しい順に並べ直して渡す
    return np.convolve(values, weights[::-1], mode="valid")
```

- `import numpy as np` は、NumPy を `np` という短い名前で使う、決まった書き方です
- `np.ones(window)` は、1 が `window` 個並んだ配列です。`window` で割ると、等しい重みになります
- `math.isclose(sum(weights), 1)` は、合計が 1 に「十分近い」かを調べます。0.2 + 0.3 + 0.5 のような小数の足し算は、ちょうど 1 にならないことがあるので、`==` では比べません
- `weights[::-1]` は、リストを逆の順に並べ直します

<!-- replay: run -->
```text
10 passed
```

### 指数平滑法

`practice/chapter09/test_forecast.py` の先頭の `import` を書き換え、テストを足します。

<!-- replay: imports practice/chapter09/test_forecast.py -->
```python
import pytest

from practice.chapter09.forecast import (
    exponential_smoothing,
    moving_average,
    weighted_moving_average,
)

DEMAND = [100, 120, 110, 130]
```

<!-- replay: add practice/chapter09/test_forecast.py -->
```python
def test_指数平滑法は前の予測に誤差のα倍を足す() -> None:
    # 100 + 0.2 × (100 − 100) = 100、100 + 0.2 × (120 − 100) = 104、…
    forecasts = exponential_smoothing(DEMAND, alpha=0.2, initial=100)
    assert forecasts.tolist() == pytest.approx([100, 100, 104, 105.2, 110.16])


def test_αが1なら予測は前の期の実績() -> None:
    forecasts = exponential_smoothing(DEMAND, alpha=1, initial=90)
    assert forecasts.tolist() == [90, 100, 120, 110, 130]


def test_αが0なら予測は最初の値のまま() -> None:
    forecasts = exponential_smoothing(DEMAND, alpha=0, initial=90)
    assert forecasts.tolist() == [90] * 5


@pytest.mark.parametrize("alpha", [-0.1, 1.1])
def test_αは0以上1以下(alpha: float) -> None:
    with pytest.raises(ValueError, match="0 以上 1 以下"):
        exponential_smoothing(DEMAND, alpha, initial=100)
```

α の両端（0 と 1）のテストは、式の意味（「まったく直さない」と「前の実績そのもの」）を確かめます。

<!-- replay: run -->
```text
ImportError: cannot import name 'exponential_smoothing'
```

<!-- replay: add practice/chapter09/forecast.py -->
```python
def exponential_smoothing(
    values: list[int], alpha: float, initial: float
) -> np.ndarray:
    """指数平滑法。次の予測 = 前の予測 + α ×（実績 − 前の予測）。

    最初の予測を initial にし、実績の数より 1 つ多い予測（最後が次の期）を返す。
    """
    if not 0 <= alpha <= 1:
        raise ValueError("平滑化定数 α は 0 以上 1 以下でなければならない")
    forecasts = np.empty(len(values) + 1)
    forecasts[0] = initial
    for t, actual in enumerate(values):
        forecasts[t + 1] = forecasts[t] + alpha * (actual - forecasts[t])
    return forecasts
```

- `np.empty(n)` は、n 個の要素の入れ物になる配列を作ります（中身は決まっていないので、すぐに上書きします）
- 指数平滑法は、1 つ前の予測を使って次を計算するので、配列全体の計算にはできません。ここだけは for 文で、1 期ずつ進めます

<!-- replay: run -->
```text
15 passed
```

### 最小二乗法と予測の誤差

<!-- replay: imports practice/chapter09/test_forecast.py -->
```python
import pytest

from practice.chapter09.forecast import (
    exponential_smoothing,
    linear_trend,
    mean_absolute_deviation,
    moving_average,
    weighted_moving_average,
)

DEMAND = [100, 120, 110, 130]
```

<!-- replay: add practice/chapter09/test_forecast.py -->
```python
def test_最小二乗法の直線の傾きと切片() -> None:
    # 期を 0, 1, 2, 3 とすると、y = 103 + 8x
    slope, intercept = linear_trend(DEMAND)
    assert slope == pytest.approx(8)
    assert intercept == pytest.approx(103)


def test_割り切れない傾きも求める() -> None:
    slope, intercept = linear_trend([1, 2, 4])
    assert slope == pytest.approx(1.5)
    assert intercept == pytest.approx(5 / 6)


def test_実績が1つでは直線を引けない() -> None:
    with pytest.raises(ValueError, match="2 つ以上"):
        linear_trend([100])


def test_平均絶対偏差は誤差の大きさの平均() -> None:
    assert mean_absolute_deviation([100, 120, 110], [110, 110, 110]) == pytest.approx(
        20 / 3
    )


def test_実績と予測の数が違えば比べられない() -> None:
    with pytest.raises(ValueError, match="数が違う"):
        mean_absolute_deviation([100, 120], [110])
```

1 つ目のテストは、手で確かめられます。x の平均は 1.5、y の平均は 115 です。x − 1.5 は −1.5、−0.5、0.5、1.5、y − 115 は −15、5、−5、15 なので、b =（22.5 − 2.5 − 2.5 + 22.5）÷（2.25 + 0.25 + 0.25 + 2.25）= 40 ÷ 5 = 8、a = 115 − 8 × 1.5 = 103 です。

<!-- replay: run -->
```text
ImportError: cannot import name 'linear_trend'
```

<!-- replay: add practice/chapter09/forecast.py -->
```python
def linear_trend(values: list[int]) -> tuple[float, float]:
    """期を 0, 1, 2, … として、最小二乗法の直線 y = 切片 + 傾き × 期 を求める。

    戻り値は（傾き, 切片）。
    """
    if len(values) < 2:
        raise ValueError("直線を引くには、実績が 2 つ以上いる")
    y = np.asarray(values, dtype=float)
    x = np.arange(len(y))
    dx = x - x.mean()
    slope = float((dx * (y - y.mean())).sum() / (dx**2).sum())
    return slope, float(y.mean() - slope * x.mean())


def mean_absolute_deviation(actual: list[int], forecast: list[float]) -> float:
    """平均絶対偏差（MAD）= 予測の誤差の大きさの平均。"""
    if len(actual) != len(forecast):
        raise ValueError("実績と予測の数が違う")
    errors = np.asarray(actual) - np.asarray(forecast)
    return float(np.abs(errors).mean())
```

- `np.arange(n)` は、0 から n − 1 までの整数の配列です
- 9.3 の式の Σ（足し合わせ）は、配列の掛け算と `sum()` にそのまま置き換わります。`dx * (y - y.mean())` は、要素ごとの掛け算です
- `float(...)` で、NumPy の数を Python の小数に戻して返します

<!-- replay: run -->
```text
20 passed
```

### 流動数曲線と、需要の読み込み

最後に、流動数曲線と、共通データの読み込みです。

<!-- replay: imports practice/chapter09/test_forecast.py -->
```python
import numpy as np
import pytest

from practice.chapter09.forecast import (
    cumulative_flow,
    exponential_smoothing,
    linear_trend,
    load_demand,
    mean_absolute_deviation,
    moving_average,
    weighted_moving_average,
)

DEMAND = [100, 120, 110, 130]
```

<!-- replay: add practice/chapter09/test_forecast.py -->
```python
def test_流動数曲線は受入と払出の累計と仕掛の数() -> None:
    received, issued, in_process = cumulative_flow([30, 20, 25], [10, 25, 20])
    assert received.tolist() == [30, 50, 75]
    assert issued.tolist() == [10, 35, 55]
    assert in_process.tolist() == [20, 15, 20]


def test_払出の累計は受入の累計を超えない() -> None:
    with pytest.raises(ValueError, match="払出の累計が、受入の累計を超える"):
        cumulative_flow([10, 10], [5, 20])


def test_受入と払出の期の数は同じ() -> None:
    with pytest.raises(ValueError, match="数が違う"):
        cumulative_flow([10, 10], [5])


def test_工場の需要の実績を読み込む() -> None:
    demand = load_demand("A")
    assert demand.shape == (24,)
    assert demand[:3].tolist() == [395, 422, 473]
    assert demand.dtype == np.int64


@pytest.mark.parametrize("product", ["D", "month"])
def test_ない製品の需要は読み込めない(product: str) -> None:
    with pytest.raises(ValueError, match=f"製品 {product} の需要がない"):
        load_demand(product)
```

2 つ目のテストは、まだ入っていないものを払い出した、ありえない記録です。`month` は CSV の列の名前ですが、製品ではないので、読み込めないことを確かめます。

<!-- replay: run -->
```text
ImportError: cannot import name 'cumulative_flow'
```

`practice/chapter09/forecast.py` の先頭の `import` を書き換え、データの場所と 2 つの関数を足します。

<!-- replay: imports practice/chapter09/forecast.py -->
```python
"""需要予測。移動平均・加重移動平均・指数平滑法・最小二乗法と、流動数曲線。"""

import csv
import math
from pathlib import Path

import numpy as np
```

<!-- replay: add practice/chapter09/forecast.py -->
```python
DEMAND_PATH = Path(__file__).resolve().parents[2] / "data" / "factory_demand.csv"


def load_demand(product: str) -> np.ndarray:
    """架空の工場の、製品ごとの月別の需要の実績（古い順）を読み込む。"""
    with open(DEMAND_PATH, encoding="utf-8", newline="") as file:
        rows = list(csv.DictReader(file))
    if product == "month" or product not in rows[0]:
        raise ValueError(f"製品 {product} の需要がない")
    return np.array([int(row[product]) for row in rows])


def cumulative_flow(
    received: list[int], issued: list[int]
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """流動数曲線。受入の累計、払出の累計、その差（仕掛の数）を返す。"""
    if len(received) != len(issued):
        raise ValueError("受入と払出の期の数が違う")
    total_in = np.cumsum(received)
    total_out = np.cumsum(issued)
    if (total_out > total_in).any():
        raise ValueError("払出の累計が、受入の累計を超える")
    return total_in, total_out, total_in - total_out
```

- `Path(__file__).resolve().parents[2]` は、このファイル（`practice/chapter09/forecast.py`）から 2 つ上のフォルダ（`python/`）です。そこから `data/factory_demand.csv` をたどります。どのフォルダで実行しても、同じファイルを読めます
- `csv.DictReader` は、CSV の 1 行目を列の名前にし、2 行目からを「列の名前 → 文字列」の辞書として 1 行ずつ返します。文字列なので、`int` で整数にします
- 累計の比べ合わせ `total_out > total_in` は、期ごとの真偽の配列になり、`any()` で 1 期でも超えていないかを調べます

<!-- replay: run -->
```text
26 passed
```

### 図

`lib/chapter09/plot.py` には、2 つの図の関数があります。`plot_trend` は、需要の散布図に最小二乗法の直線を重ねます。

```python
def plot_trend(product: str) -> Figure:
    """月（1〜24）と需要の散布図に、最小二乗法の直線を重ねた図を返す。

    題名に、1 か月あたりの増減を書く。図の中の文字は英語にする。
    """
    actual = load_demand(product)
    slope, intercept = linear_trend(actual.tolist())
    months = list(range(1, len(actual) + 1))
    fig, ax = plt.subplots()
    ax.scatter(months, actual, label="Actual")
    # 期 0 が 1 か月目なので、月 m の直線の値は 切片 + 傾き × (m − 1)
    ends = [intercept, intercept + slope * (len(actual) - 1)]
    ax.plot([1, len(actual)], ends, linestyle="--", label="Least squares")
    ax.set_xlim(0, len(actual) + 1)
    ax.set_ylim(0, 700)
    ax.set_xlabel("Month")
    ax.set_ylabel("Demand (units)")
    ax.set_title(f"Product {product}: {slope:+.1f} units per month")
    ax.legend(loc="lower right")
    fig.tight_layout()
    plt.close(fig)
    return fig
```

- `ax.scatter(x, y)` は、線で結ばずに点だけを打ちます。打った点は `ax.lines` ではなく `ax.collections` に入るので、テストでは `ax.collections[0].get_offsets()` で点の座標を確かめます
- `{slope:+.1f}` の `+` は、正の数にも符号を付ける書式です

`plot_forecast(alpha, window)` は、9.1 の図を描きます。指数平滑法の初期値を 1 か月目の実績にし、2 つの予測の MAD を、どちらも予測がそろう `window + 1` か月目から 24 か月目までで比べます。図のテスト（`test/chapter09/test_plot.py`）は、線の点の数と最初の値、題名の MAD、軸の範囲を確かめます。

### Refactor

移動平均と加重移動平均は、どちらも `np.convolve` の 1 行で、違いは渡す重みだけです。どの関数も、for 文で 1 期ずつ足す代わりに、配列全体の計算で書いたので、式の Σ とコードが 1 対 1 で対応しています。for 文が残るのは、前の結果を使う指数平滑法だけです。完成形は `lib/chapter09/` で、自分で書いたテストに、図のテストを足しています。

```bash
uv run pytest test/chapter09
```

```text
38 passed
```

### 予想の答え合わせ

次の内容を `practice/chapter09/answer.py` に保存して、`uv run python -m practice.chapter09.answer` で実行します。

```python
from lib.chapter09.forecast import exponential_smoothing, moving_average

print(f"移動平均 {moving_average([100, 120, 110, 130], 3)[-1]:.0f} 個")
print(f"α 0.2 {exponential_smoothing([120], 0.2, 100)[-1]:.0f} 個")
print(f"α 0.8 {exponential_smoothing([120], 0.8, 100)[-1]:.0f} 個")
```

```text
移動平均 120 個
α 0.2 104 個
α 0.8 116 個
```

- 1 つ目の問い: 直近 3 か月は 120、110、130 個なので、平均は 120 個です
- 2 つ目の問い: 外れは 120 − 100 = 20 個です。α 0.2 なら 20 × 0.2 = 4 個だけ直して 104 個、α 0.8 なら 16 個直して 116 個です
- 3 つ目の問い: **α 0.9** です。外れの 9 割を次の予測に取り込むからです。ノートブックで α を 0.1 にすると、13 か月目からの増加に、予測がなかなか追いつかないことが見えます

### ノートブックで試す

`notebooks/ch09_numpy_and_demand_forecast.ipynb` を開き（起動は `uv run jupyter lab --notebook-dir notebooks`）、Run All Cells で実行します。平滑化定数 α と、移動平均の期間をスライダーで動かします。初期値（α 0.3、期間 3）では、MAD は指数平滑法が 29.7 個、移動平均が 27.8 個です。α を 0.1 に下げると、指数平滑法の線は実績に遅れてついていき、MAD は 50 個を超えます。

## 9.5 規則で言うと

1. **予測は、ならす力と、追いつく速さの取引である。** 移動平均の期間を長く、α を小さくするほどならされ、変化には遅れる
2. **方法の良し悪しは、同じ期間の誤差で比べる**
3. **配列全体の計算で書くと、式とコードが 1 対 1 で対応する。** 前の結果を使う計算だけ、for 文で 1 期ずつ進める

| 混同しやすい点 | 違い（コードで言うと） |
| :--- | :--- |
| 移動平均の期間と、指数平滑法の α | 期間は `window`（整数、大きいほどならす）、α は `alpha`（0〜1、小さいほどならす）で、向きが逆です |
| 加重移動平均の重みの順 | この章の関数は、重みを古い順に受け取ります。`np.convolve` は逆の順に掛けるので、関数の中で `weights[::-1]` にしています |
| 平滑化定数 α と、第 10 章の α | 第 10 章の α は、抜取検査の生産者危険で、別の意味です |
| 配列の `*` とリストの `*` | `np.array([1, 2]) * 2` は `[2, 4]`、`[1, 2] * 2` は `[1, 2, 1, 2]` です |
| 流動数曲線の縦の差と横の差 | 縦の差（`total_in - total_out`）は仕掛の数、横の差は滞留時間です。この章でコードにしたのは縦の差です |

**このモデルが成り立たない場面**: この章の方法は、どれも「過去の動きが、この先も続く」と仮定しています。新製品で実績がないとき、値上げや販促、取引先の増減のように、需要を動かす原因がわかっているときは、過去の実績だけでは予測できません。また、製品 A の需要には、季節による上がり下がりも混ぜてありますが、この章の方法は季節を区別しません。季節の型があるときは、季節指数で割ってから予測するなどの工夫が要ります。最小二乗法の直線も、ずっと増え続けるわけではないので、遠い先まで延ばすほど外れます。

## 9.6 練習問題

| 種類 | 問題 |
| :--- | :--- |
| 想起 | 本文を閉じて、指数平滑法の式を紙に書いてください。α が 0 と 1 のとき、予測がどうなるかも書いてください |
| 生成 | 最小二乗法の直線で、期 `period`（0 から数える）の予測を返す関数 `trend_forecast(values, period)` を、テストから書いてください |
| 多様 | 最初の予測が 100 個、α が 0.5 で、実績が 120 個、80 個と続きました。2 か月目と 3 か月目の予測を、手で計算してから確かめてください |
| 交互 | 第 8 章の復習です。1 日の需要の標準偏差が 8 個、調達期間が 4 日のとき、サービス率 95% の安全在庫は何個ですか |

??? note "解答（先に自分で取り組んでから、開いてください）"

    **想起**: 9.1 の「式とコードの対応」と、9.3 の表と見比べます。α が 0 なら予測は最初の値のまま、1 なら前の期の実績そのものです。

    **生成**: `linear_trend` の直線の式に、期を入れます。

    ```python
    def trend_forecast(values: list[int], period: int) -> float:
        slope, intercept = linear_trend(values)
        return intercept + slope * period


    def test_直線を延ばして次の期を予測する() -> None:
        # 103 + 8 × 4 = 135
        assert trend_forecast([100, 120, 110, 130], 4) == pytest.approx(135)
    ```

    **多様**: 100 + 0.5 ×（120 − 100）= 110 個、110 + 0.5 ×（80 − 110）= 95 個です。

    ```python
    def test_多様の解答() -> None:
        forecasts = exponential_smoothing([120, 80], 0.5, 100)
        assert forecasts.tolist() == [100, 110, 95]
    ```

    **交互**: 1.645 × 8 × √4 = 26.3 なので、切り上げて 27 個です。第 8 章の図の点線の高さです。

    ```python
    def test_交互の解答() -> None:
        assert safety_stock(0.95, 8, 4) == 27
    ```

## 9.7 振り返り

- 予想は当たりましたか。3 つ目の問いで α を取り違えた人は、α が「外れを取り込む割合」であることを、式で確かめてください
- この章の関数のうち、for 文を使ったものと、使わなかったものを挙げ、なぜその違いが出るのかを説明してください

## 9.8 まとめ

- NumPy の配列で、移動平均・加重移動平均を `np.convolve` の 1 行で計算した
- 指数平滑法で、前の予測を外れの α 倍だけ直し、α の大きさで追いつく速さが変わることを確かめた
- 最小二乗法で需要の傾向の直線を引き、散布図に重ねた。予測の外れを MAD で比べた
- 流動数曲線で、受入と払出の累計から仕掛の数を求めた

第 10 章では、SciPy を使って、品質を管理します。
