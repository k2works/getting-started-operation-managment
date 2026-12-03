---
type: Article
title: "第 7 章: 図の描き方と在庫の発注方式"
description: "経済的発注量・在庫費用・発注点・有効在庫・定期発注の発注量を関数にし、在庫の費用曲線を matplotlib で描きながら、図の描き方とテストの仕方を学ぶ。"
tags: [article,operation-management-programming,python]
status: draft
generated: { by: claude-code, at: 2026-12-03T00:00:00Z }
---

# 第 7 章: 図の描き方と在庫の発注方式

## 7.1 この章の地図

この章では、在庫を「いつ」「いくつ」発注するかを決める式を、Python で書きます。あわせて、ここからは図を自分で描きます。

![在庫の費用曲線](images/ch07-inventory-cost.png)

図は、年間に 1,200 個売れる、単価 500 円の品目の例です。横軸は 1 回の発注量、縦軸は 1 年間の費用です。破線が発注にかかる費用（Ordering cost）、点線が在庫を持つ費用（Holding cost）、実線がその合計（Total cost）です。1 回にたくさん発注すると、発注の回数が減って発注の費用は下がりますが、在庫が増えて保管の費用が上がります。合計がいちばん低くなる黒い点の発注量が、**経済的発注量**（EOQ）です。

| 項目 | 内容 |
| :--- | :--- |
| 運営管理の題材 | 在庫の過剰と過少、定量発注方式と定期発注方式、経済的発注量、発注点、有効在庫、在庫の用語。購買管理と外注管理 |
| 新しく使う Python | matplotlib（図と軸、線の描き方）、図のデータのテスト |
| あわせて出てくる | `math.sqrt`、`max`、キーワード引数をまとめて受け取る `**` |
| ファイル | 実装: `lib/chapter07/inventory.py`、`lib/chapter07/plot.py`（図）／テスト: `test/chapter07/`（自分で書くときは `practice/chapter07/`） |
| 前提 | [第 6 章](06-modules-and-mrp.md) まで。特に、第 4 章の関数から関数を呼ぶ書き方 |

### 式とコードの対応

| 運営管理の式 | コードの名前 |
| :--- | :--- |
| 経済的発注量 = √（2 × 年間の需要量 × 1 回の発注費 ÷ 1 個の年間の保管費） | `eoq` |
| 在庫費用 = 発注の回数 × 発注費 + 平均の在庫 × 保管費 | `total_inventory_cost` |
| 発注点 = 1 日の需要量 × 調達期間 + 安全在庫 | `reorder_point` |
| 有効在庫 = 手持ちの在庫 + 発注残 − 引当済 | `available_inventory` |
| 定期発注の発注量 =（発注間隔 + 調達期間）の需要 + 安全在庫 − 有効在庫 | `periodic_order_quantity` |

## 7.2 予想する

紙で答えてから、先へ進みます。年間の需要量は 1,200 個、1 回の発注費は 2,000 円、1 個を 1 年持つ保管費は 120 円です。

1. 経済的発注量は何個で、そのときの 1 年間の在庫費用はいくらですか
2. 発注費が 4 倍（8,000 円）になると、経済的発注量は何倍になりますか
3. 1 日に 5 個売れ、発注から入荷まで 6 日かかり、安全在庫を 10 個持ちます。在庫が何個まで減ったら、発注しますか

## 7.3 発注方式の考え方

### 在庫は、多すぎても少なすぎても困る

在庫が多すぎると、置き場所と管理の費用がかかり、売れ残りや傷みの心配も出て、お金が在庫に寝てしまいます。少なすぎると、品切れで販売の機会を逃したり、生産が止まったりします。在庫の管理は、この 2 つの間で、発注の **時期** と **量** を決める仕事です。

### 定量発注方式と定期発注方式

| 方式 | 発注の時期 | 発注の量 | 向く品目 |
| :--- | :--- | :--- | :--- |
| **定量発注方式** | 在庫が **発注点** まで減ったとき（時期が変わる） | 毎回同じ（経済的発注量など） | 単価が低く、需要が安定した品目 |
| **定期発注方式** | 決まった間隔（毎週、毎月など） | 毎回計算する（量が変わる） | 単価が高い、需要が変わりやすい品目 |

定量発注方式は、在庫を見張って発注点で発注するだけなので、管理の手間が少なくて済みます。定期発注方式は、発注のたびに需要を見直して量を決めるので、手間はかかりますが、需要の変化に合わせられます。重要な品目（第 11 章の ABC 分析の A 品目）を定期発注、それ以外を定量発注にする使い分けがあります。

### 経済的発注量

1 年間の需要量を D、1 回の発注費を S、1 個を 1 年持つ保管費を H、1 回の発注量を Q とします。

- 発注の回数は D ÷ Q 回なので、発注の費用は D ÷ Q × S です
- 在庫は、入荷した直後の Q 個から 0 個まで一定の速さで減るので、平均の在庫は Q ÷ 2 個です。保管の費用は Q ÷ 2 × H です

Q を増やすと、発注の費用は減り、保管の費用は増えます。この 2 つの費用が等しくなる Q で、合計が最も小さくなります。D ÷ Q × S = Q ÷ 2 × H を Q について解くと、次の式になります。

$$Q = \sqrt{\frac{2DS}{H}}$$

この式は、需要が一定で、品切れがなく、発注した量が一度に入荷し、費用の単価が変わらないことを前提にしています。保管費 H は、単価 × **保管費用率**（倉庫・保険・金利などが、在庫の金額の何 % にあたるか）で表すことがよくあります。単価 500 円、保管費用率 24% なら、H は 120 円です。

### 発注点と定期発注の発注量

定量発注方式では、発注してから入荷するまでの **調達期間**（リードタイム）の間も、品物は売れ続けます。その間の需要と、予想より売れたときの備えの **安全在庫** を足した量が、**発注点** です。安全在庫の決め方は、第 8 章で扱います。

定期発注方式では、今回の発注は、次の発注が入荷するまで（発注間隔 + 調達期間）の需要を賄う必要があります。その需要と安全在庫を足し、今の在庫で賄える分を引いた量を発注します。

### 有効在庫と在庫の用語

発注を決めるときの「今の在庫」は、倉庫にある数だけではありません。発注したがまだ入荷していない **発注残** を足し、出荷が決まっている **引当済** の分を引いた **有効在庫** で考えます。発注残を数え忘れると、同じ品物を二重に発注してしまいます。

| 用語 | 意味 |
| :--- | :--- |
| ロットサイズ在庫 | まとめて発注・生産するために生じる在庫。経済的発注量の Q ÷ 2 がこれにあたります |
| 安全在庫 | 需要や調達期間のばらつきに備える在庫 |
| 見越在庫 | 季節の需要の山や値上がりなど、先の変化を見越して、前もって持つ在庫 |
| エシェロン在庫 | ある段階（工場、倉庫など）の在庫に、その下流（店舗など）にある在庫を足したもの |

### 購買管理と外注管理

発注の先にある、買い方の考え方も整理しておきます。この節は説明だけで、コードにはしません。

- **購買管理の 5 原則**: 適正な取引先から、適正な品質の物を、適正な数量だけ、適正な時期に、適正な価格で買う
- 必要なときに必要な分だけ買う **当用買い** と、量や価格を前もって決めておく **長期契約** があります
- 取引先の選び方には、複数の相手に価格を出させて最も有利な相手と契約する **競争入札**、複数の見積りを比べる **見積合わせ**、相手を 1 社に決めて契約する **随意契約** があります
- 自社で作るか外に頼むかを決めることを **内外製区分** といいます。工場を持たずに設計と販売に集中する **ファブレス**、相手先のブランドで製品を作る **OEM** という形もあります

## 7.4 プログラミング

### Red と Green: 経済的発注量

`practice/chapter07/` を作り（`mkdir practice/chapter07`）、`practice/chapter07/test_inventory.py` にテストを書きます。割り切れる値（200 個）だけでなく、割り切れない値と、需要が 0 の境界も、最初から確かめます。

<!-- replay: imports practice/chapter07/test_inventory.py -->
```python
import pytest

from practice.chapter07.inventory import eoq
```

<!-- replay: add practice/chapter07/test_inventory.py -->
```python
def test_経済的発注量は2DSをHで割った平方根() -> None:
    assert eoq(1200, 2000, 120) == pytest.approx(200)


def test_割り切れない経済的発注量は小数になる() -> None:
    assert eoq(1000, 2000, 120) == pytest.approx(182.574, abs=1e-3)


def test_発注費が4倍になると経済的発注量は2倍() -> None:
    assert eoq(1200, 8000, 120) == pytest.approx(2 * eoq(1200, 2000, 120))


def test_需要が0なら経済的発注量は0() -> None:
    assert eoq(0, 2000, 120) == 0


@pytest.mark.parametrize(
    ("demand", "order_cost", "holding_cost", "message"),
    [
        (-1, 2000, 120, "需要量は 0 以上"),
        (1200, 0, 120, "発注費は 1 円以上"),
        (1200, 2000, 0, "保管費は 0 より大きく"),
    ],
)
def test_経済的発注量の値の範囲(
    demand: int, order_cost: int, holding_cost: float, message: str
) -> None:
    with pytest.raises(ValueError, match=message):
        eoq(demand, order_cost, holding_cost)
```

`pytest.approx(182.574, abs=1e-3)` は、差が 0.001 以内なら等しいとみなします。

<!-- replay: run -->
```text
ModuleNotFoundError: No module named 'practice.chapter07.inventory'
```

`practice/chapter07/inventory.py` に書きます。この章の関数は「0 以上」の確かめが多いので、確かめる関数を 1 つ作って使い回します。

<!-- replay: set practice/chapter07/inventory.py -->
```python
"""在庫の発注方式。経済的発注量、在庫費用、発注点、有効在庫、定期発注の発注量。"""

import math


def _check_non_negative(**values: int) -> None:
    """名前つきの値が、すべて 0 以上であることを確かめる。"""
    for name, value in values.items():
        if value < 0:
            raise ValueError(f"{name}は 0 以上でなければならない")


def eoq(annual_demand: int, order_cost: int, holding_cost: float) -> float:
    """経済的発注量 = √（2 × 年間の需要量 × 1 回の発注費 ÷ 1 個の年間の保管費）。"""
    _check_non_negative(需要量=annual_demand)
    if order_cost < 1:
        raise ValueError("発注費は 1 円以上でなければならない")
    if holding_cost <= 0:
        raise ValueError("保管費は 0 より大きくなければならない")
    return math.sqrt(2 * annual_demand * order_cost / holding_cost)
```

- `**values` は、`名前=値` の形で渡した引数を、まとめて辞書で受け取ります。`_check_non_negative(需要量=annual_demand)` と呼ぶと、`values` は `{"需要量": annual_demand}` になり、名前をエラーの文に使えます
- `math.sqrt` は平方根です。`import math` で、標準ライブラリの `math` モジュールを読み込みます
- 発注費が 0 だと、経済的発注量は 0 になり、「発注しない」という意味のない答えになります。保管費が 0 だと、割り算ができません。どちらもエラーにします

<!-- replay: run -->
```text
7 passed
```

### 在庫費用

経済的発注量の前後で、在庫費用が本当に増えるかを確かめます。`import` を書き換えて、テストを足します。

<!-- replay: imports practice/chapter07/test_inventory.py -->
```python
import pytest

from practice.chapter07.inventory import eoq, total_inventory_cost
```

<!-- replay: add practice/chapter07/test_inventory.py -->
```python
def test_在庫費用は発注費と保管費の和() -> None:
    # 発注 6 回 × 2,000 円 + 平均在庫 100 個 × 120 円
    assert total_inventory_cost(1200, 2000, 120, 200) == pytest.approx(24_000)


def test_経済的発注量より多くても少なくても在庫費用は増える() -> None:
    best = total_inventory_cost(1200, 2000, 120, 200)
    assert total_inventory_cost(1200, 2000, 120, 150) > best
    assert total_inventory_cost(1200, 2000, 120, 250) > best


def test_発注量が1でも在庫費用を計算できる() -> None:
    assert total_inventory_cost(1200, 2000, 120, 1) == pytest.approx(2_400_060)


@pytest.mark.parametrize("quantity", [0, -1])
def test_発注量は1以上(quantity: int) -> None:
    with pytest.raises(ValueError, match="発注量は 1 以上"):
        total_inventory_cost(1200, 2000, 120, quantity)
```

<!-- replay: run -->
```text
ImportError: cannot import name 'total_inventory_cost'
```

<!-- replay: add practice/chapter07/inventory.py -->
```python
def total_inventory_cost(
    annual_demand: int, order_cost: int, holding_cost: float, order_quantity: float
) -> float:
    """年間の在庫費用 = 発注の回数 × 発注費 + 平均の在庫 × 保管費。"""
    if order_quantity < 1:
        raise ValueError("発注量は 1 以上でなければならない")
    ordering = annual_demand / order_quantity * order_cost
    holding = order_quantity / 2 * holding_cost
    return ordering + holding
```

発注量の型を `float` にしたのは、`eoq` が返す小数の発注量でも、在庫費用を計算できるようにするためです。

<!-- replay: run -->
```text
12 passed
```

### 発注点と有効在庫

<!-- replay: imports practice/chapter07/test_inventory.py -->
```python
import pytest

from practice.chapter07.inventory import (
    available_inventory,
    eoq,
    reorder_point,
    total_inventory_cost,
)
```

<!-- replay: add practice/chapter07/test_inventory.py -->
```python
def test_発注点は調達期間の需要と安全在庫の和() -> None:
    assert reorder_point(5, 6, 10) == 40


def test_安全在庫の既定値は0() -> None:
    assert reorder_point(5, 6) == 30


def test_調達期間が0なら発注点は安全在庫() -> None:
    assert reorder_point(5, 0, 10) == 10


@pytest.mark.parametrize(
    ("daily", "lead_time", "safety"), [(-1, 6, 10), (5, -1, 10), (5, 6, -1)]
)
def test_発注点の値は0以上(daily: int, lead_time: int, safety: int) -> None:
    with pytest.raises(ValueError, match="0 以上"):
        reorder_point(daily, lead_time, safety)


def test_有効在庫は手持ちと発注残から引当済を引く() -> None:
    assert available_inventory(on_hand=30, on_order=50, allocated=20) == 60


def test_引当が多ければ有効在庫は負になる() -> None:
    assert available_inventory(on_hand=10, on_order=0, allocated=25) == -15


@pytest.mark.parametrize(
    ("on_hand", "on_order", "allocated"), [(-1, 0, 0), (0, -1, 0), (0, 0, -1)]
)
def test_有効在庫の値は0以上(on_hand: int, on_order: int, allocated: int) -> None:
    with pytest.raises(ValueError, match="0 以上"):
        available_inventory(on_hand, on_order, allocated)
```

有効在庫は、引当済が手持ちと発注残より多いと、負になります。負の値は「次の入荷で足りない分」を表すので、0 に切り上げずにそのまま返します。

<!-- replay: run -->
```text
ImportError: cannot import name 'available_inventory'
```

<!-- replay: add practice/chapter07/inventory.py -->
```python
def reorder_point(daily_demand: int, lead_time: int, safety_stock: int = 0) -> int:
    """発注点 = 1 日の需要量 × 調達期間 + 安全在庫。"""
    _check_non_negative(需要量=daily_demand, 調達期間=lead_time, 安全在庫=safety_stock)
    return daily_demand * lead_time + safety_stock


def available_inventory(on_hand: int, on_order: int, allocated: int) -> int:
    """有効在庫 = 手持ちの在庫 + 発注残 − 引当済（出荷が決まった分）。"""
    _check_non_negative(手持ち=on_hand, 発注残=on_order, 引当済=allocated)
    return on_hand + on_order - allocated
```

<!-- replay: run -->
```text
23 passed
```

### 定期発注の発注量

定期発注の発注量は、発注点の式の「調達期間」を「発注間隔 + 調達期間」に変えて、有効在庫を引いた量です。`reorder_point` を使い回せます。

<!-- replay: imports practice/chapter07/test_inventory.py -->
```python
import pytest

from practice.chapter07.inventory import (
    available_inventory,
    eoq,
    periodic_order_quantity,
    reorder_point,
    total_inventory_cost,
)
```

<!-- replay: add practice/chapter07/test_inventory.py -->
```python
def test_定期発注の発注量は次の入荷までの需要と安全在庫から有効在庫を引く() -> None:
    # (発注間隔 7 日 + 調達期間 3 日) × 5 個 + 安全在庫 10 個 − 有効在庫 25 個
    assert periodic_order_quantity(5, 7, 3, 10, 25) == 35


def test_有効在庫が足りていれば定期発注の発注量は0() -> None:
    assert periodic_order_quantity(5, 7, 3, 10, 60) == 0
    assert periodic_order_quantity(5, 7, 3, 10, 70) == 0


def test_有効在庫が負なら定期発注で埋める() -> None:
    assert periodic_order_quantity(5, 7, 3, 10, -15) == 75


@pytest.mark.parametrize(
    ("daily", "period", "lead_time", "safety"),
    [(-1, 7, 3, 10), (5, 0, 3, 10), (5, 7, -1, 10), (5, 7, 3, -1)],
)
def test_定期発注の値の範囲(
    daily: int, period: int, lead_time: int, safety: int
) -> None:
    with pytest.raises(ValueError):
        periodic_order_quantity(daily, period, lead_time, safety, 0)
```

<!-- replay: run -->
```text
ImportError: cannot import name 'periodic_order_quantity'
```

<!-- replay: add practice/chapter07/inventory.py -->
```python
def periodic_order_quantity(
    daily_demand: int,
    review_period: int,
    lead_time: int,
    safety_stock: int,
    available: int,
) -> int:
    """定期発注の発注量 =（発注間隔 + 調達期間）の需要 + 安全在庫 − 有効在庫。

    有効在庫で足りるときは、発注しない（0）。
    """
    if review_period < 1:
        raise ValueError("発注間隔は 1 以上でなければならない")
    _check_non_negative(調達期間=lead_time)
    needed = reorder_point(daily_demand, review_period + lead_time, safety_stock)
    return max(needed - available, 0)
```

- `max(needed - available, 0)` は、2 つのうち大きい方を返します。足りているときに、負の発注量を返さないためです
- 調達期間は、`reorder_point` に渡す前に、この関数で確かめます。`review_period + lead_time` の和にしてから渡すと、調達期間が −1 でも和は正になり、誤りを見逃すからです。テストの `(5, 7, -1, 10)` は、この見逃しで落ちます

<!-- replay: run -->
```text
30 passed
```

### matplotlib の基本

**matplotlib** は、図を描くライブラリです。次の内容を `practice/chapter07/first_figure.py` に保存して、`uv run python -m practice.chapter07.first_figure` で実行すると、`practice/chapter07/first_figure.png` ができます。

```python
import matplotlib.pyplot as plt

fig, ax = plt.subplots()
ax.plot([100, 200, 400], [24_000, 24_000, 30_000], label="Total cost")
ax.plot([200], [24_000], "o", color="black", label="EOQ")
ax.set_xlabel("Order quantity (units)")
ax.legend()
fig.savefig("practice/chapter07/first_figure.png")
plt.close(fig)
```

- `plt.subplots()` は、図の全体（`fig`）と、その中のグラフの領域（`ax`）を作ります
- `ax.plot(x の値の並び, y の値の並び)` は、点を結んで線を引きます。`"o"` を渡すと、線ではなく丸い印を描きます
- `label` は線の名前で、`ax.legend()` で凡例に出ます
- `plt.close(fig)` は、使い終わった図を片づけます

図の中の文字は、英語にします。日本語のフォントがない環境では、日本語が四角の記号になるからです。

### 図もテストする

図は、見た目ではなく、**描いたデータ** をテストします。`practice/chapter07/test_plot.py` を作ります。`ax.lines` には、描いた線が入っています。`np.asarray(...).tolist()` は、線の座標を、ふつうのリストに変えます（NumPy は第 9 章で学びます）。

<!-- replay: imports practice/chapter07/test_plot.py -->
```python
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure

from practice.chapter07.plot import plot_inventory_cost
```

<!-- replay: add practice/chapter07/test_plot.py -->
```python
def _lines(fig: Figure) -> dict[str, tuple[list[float], list[float]]]:
    """凡例の名前 -> (x の値, y の値)。"""
    (ax,) = fig.axes
    return {
        str(line.get_label()): (
            np.asarray(line.get_xdata()).tolist(),
            np.asarray(line.get_ydata()).tolist(),
        )
        for line in ax.lines
    }


def test_発注量を20から800まで20刻みで変えて費用の線を描く() -> None:
    lines = _lines(plot_inventory_cost(2000, 24))
    quantities = list(range(20, 801, 20))
    assert lines["Ordering cost"][0] == quantities
    assert lines["Ordering cost"][1][:2] == [120_000, 60_000]
    assert lines["Holding cost"][1][:2] == [1_200, 2_400]
    assert lines["Total cost"][1][:2] == [121_200, 62_400]


def test_経済的発注量に印を付ける() -> None:
    lines = _lines(plot_inventory_cost(2000, 24))
    assert lines["EOQ"] == ([200], [24_000])


def test_題名に経済的発注量と在庫費用を書く() -> None:
    (ax,) = plot_inventory_cost(2000, 24).axes
    assert ax.get_title() == "EOQ 200 units, total 24,000 yen/year"


def test_割り切れない経済的発注量は題名で丸める() -> None:
    (ax,) = plot_inventory_cost(3000, 24).axes
    assert ax.get_title() == "EOQ 245 units, total 29,394 yen/year"


def test_軸の範囲は動かさない() -> None:
    for order_cost, rate in [(500, 10), (8000, 40)]:
        (ax,) = plot_inventory_cost(order_cost, rate).axes
        assert ax.get_xlim() == (0, 800)
        assert ax.get_ylim() == (0, 100_000)


def test_pyplotに図を残さない() -> None:
    plt.close("all")
    plot_inventory_cost(2000, 24)
    assert plt.get_fignums() == []
```

軸の範囲を値によって変えると、スライダーを動かしても曲線の形が同じに見えて、変化が分かりません。範囲を固定して、それをテストで守ります。

<!-- replay: run -->
```text
ModuleNotFoundError: No module named 'practice.chapter07.plot'
```

`practice/chapter07/plot.py` を書きます。計算は、`lib/chapter07/inventory.py` の関数を使います。図の関数は、図を **返すだけ** にします。ファイルに保存するか、ノートブックに表示するかは、呼ぶ側が決めます。

<!-- replay: set practice/chapter07/plot.py -->
```python
"""在庫の費用曲線。発注量ごとに、発注費・保管費・在庫費用を描き、経済的発注量に印を付ける。"""

import matplotlib.pyplot as plt
from matplotlib.figure import Figure

from lib.chapter07.inventory import eoq, total_inventory_cost

ANNUAL_DEMAND = 1200
UNIT_COST = 500


def plot_inventory_cost(order_cost: int, holding_rate_percent: int) -> Figure:
    """年間の需要 1,200 個、単価 500 円の品目の、在庫費用の図を返す。

    保管費は、単価 × 保管費用率（パーセント）。図の中の文字は英語にする。
    """
    holding_cost = UNIT_COST * holding_rate_percent / 100
    quantities = list(range(20, 801, 20))
    ordering = [ANNUAL_DEMAND / q * order_cost for q in quantities]
    holding = [q / 2 * holding_cost for q in quantities]
    totals = [
        total_inventory_cost(ANNUAL_DEMAND, order_cost, holding_cost, q)
        for q in quantities
    ]
    best = eoq(ANNUAL_DEMAND, order_cost, holding_cost)
    best_cost = total_inventory_cost(ANNUAL_DEMAND, order_cost, holding_cost, best)
    fig, ax = plt.subplots()
    ax.plot(quantities, ordering, linestyle="--", label="Ordering cost")
    ax.plot(quantities, holding, linestyle=":", label="Holding cost")
    ax.plot(quantities, totals, label="Total cost")
    ax.plot([best], [best_cost], "o", color="black", label="EOQ")
    ax.set_xlim(0, 800)
    ax.set_ylim(0, 100_000)
    ax.set_xlabel("Order quantity (units)")
    ax.set_ylabel("Cost per year (yen)")
    ax.yaxis.set_major_formatter("{x:,.0f}")
    ax.set_title(f"EOQ {best:.0f} units, total {best_cost:,.0f} yen/year")
    ax.legend()
    fig.tight_layout()
    plt.close(fig)
    return fig
```

- `range(20, 801, 20)` は、20 から 800 まで、20 刻みの整数です。終わりの 801 は含みません
- `linestyle` の `"--"` は破線、`":"` は点線です
- `set_xlim`・`set_ylim` は、軸の範囲を決めます。`yaxis.set_major_formatter("{x:,.0f}")` は、縦軸の目盛りを 3 桁区切りにします
- `fig.tight_layout()` は、軸の名前などが、はみ出さないように並べ直します

<!-- replay: run -->
```text
36 passed
```

### Refactor

0 以上の確かめを `_check_non_negative` に、発注点の式を `reorder_point` にまとめたので、定期発注の関数は、何を足して何を引くかだけを書いています。図の関数も、在庫費用の式を書き直さずに `total_inventory_cost` を呼びます。完成形は `lib/chapter07/` で、完成形のテストには、境界の値（発注費 1 円、保管費 1 円未満、小さい値の割り算、発注間隔 1 日）の 4 件と、発注の回数が割り切れない発注量の図のテスト 1 件を足しています。章のテストは、次のとおりです。

```bash
uv run pytest test/chapter07
```

```text
41 passed
```

### 予想の答え合わせ

次の内容を `practice/chapter07/answer.py` に保存して、`uv run python -m practice.chapter07.answer` で実行します。

```python
from lib.chapter07.inventory import eoq, reorder_point, total_inventory_cost

best = eoq(1200, 2000, 120)
cost = total_inventory_cost(1200, 2000, 120, best)
print(f"経済的発注量 {best:.0f} 個、在庫費用 {cost:,.0f} 円")
print(f"発注費が 4 倍のとき {eoq(1200, 8000, 120) / best:.0f} 倍")
print(f"発注点 {reorder_point(5, 6, 10)} 個")
```

```text
経済的発注量 200 個、在庫費用 24,000 円
発注費が 4 倍のとき 2 倍
発注点 40 個
```

- 1 つ目の問い: √（2 × 1,200 × 2,000 ÷ 120）= √40,000 = 200 個です。発注は年 6 回で発注の費用が 12,000 円、平均の在庫 100 個で保管の費用が 12,000 円、合わせて 24,000 円です。2 つの費用が等しくなっています
- 2 つ目の問い: 4 倍ではなく、**2 倍** です。発注費は平方根の中にあるので、4 倍は √4 = 2 倍になります
- 3 つ目の問い: 5 × 6 + 10 = 40 個です

### ノートブックで試す

`notebooks/ch07_plotting_and_inventory.ipynb` を開き（起動は `uv run jupyter lab --notebook-dir notebooks`）、Run All Cells で実行します。スライダーで発注費と保管費用率を動かします。発注費を上げると経済的発注量は右に、保管費用率を上げると左に動きます。どの値でも、黒い点の真下で、発注費の線と保管費の線が交わることを確かめます。

## 7.5 規則で言うと

1. **増やすと減る費用と、増やすと増える費用の釣り合いを探す。** 経済的発注量は、その釣り合いの点です
2. **「今の在庫」は有効在庫で数える。** 発注残を数え忘れると、二重に発注します
3. **図は、データをテストする。** 軸の範囲のように、見た目を決める値もテストで守る

| 混同しやすい点 | 違い（コードで言うと） |
| :--- | :--- |
| 定量発注と定期発注 | 定量発注は、発注量が毎回同じ（`eoq`）で、時期を `reorder_point` で決めます。定期発注は、時期が決まっていて、量を毎回 `periodic_order_quantity` で計算します |
| 発注点と定期発注の発注量 | どちらも `reorder_point` の式ですが、定期発注では期間が「発注間隔 + 調達期間」になり、有効在庫を引きます |
| 手持ちの在庫と有効在庫 | `available_inventory` は、手持ちに発注残を足し、引当済を引きます |
| 発注費と保管費 | 発注費は 1 回あたり（`order_cost`）、保管費は 1 個・1 年あたり（`holding_cost`）です |

**このモデルが成り立たない場面**: 経済的発注量は、需要が一定で、費用の単価が変わらないことを前提にしています。まとめて買うと値引きがある場合や、置き場所に上限がある場合は、合計の費用の曲線そのものが変わります。また、この章の発注点と定期発注の発注量は、1 日の需要量と調達期間を一定としています。ばらつきは、第 8 章で扱います。

## 7.6 練習問題

| 種類 | 問題 |
| :--- | :--- |
| 想起 | 本文を閉じて、経済的発注量の式と、定量発注方式と定期発注方式の違い（時期と量）を、紙に書いてください |
| 生成 | 発注量と安全在庫から、平均の在庫（発注量 ÷ 2 + 安全在庫）を返す関数 `average_inventory(order_quantity, safety_stock)` を、テストから書いてください |
| 多様 | 年間の需要量 1,800 個、発注費 2,500 円、保管費 100 円のとき、経済的発注量と在庫費用を、手で計算してから確かめてください |
| 交互 | 第 2 章の復習です。単価（原価）500 円の品目に、売価の 30% の値入をすると、売価はいくらですか |

??? note "解答（先に自分で取り組んでから、開いてください）"

    **想起**: 7.1 の「式とコードの対応」と、7.3 の表と見比べます。

    **生成**: テストと実装の例です。

    ```python
    def average_inventory(order_quantity: float, safety_stock: int) -> float:
        return order_quantity / 2 + safety_stock


    def test_平均の在庫は発注量の半分と安全在庫の和() -> None:
        assert average_inventory(200, 10) == 110
        assert average_inventory(25, 0) == 12.5
    ```

    **多様**: √（2 × 1,800 × 2,500 ÷ 100）= √90,000 = 300 個です。発注は年 6 回で 15,000 円、平均の在庫 150 個で 15,000 円、合わせて 30,000 円です。

    ```python
    def test_多様の解答() -> None:
        assert eoq(1800, 2500, 100) == pytest.approx(300)
        assert total_inventory_cost(1800, 2500, 100, 300) == pytest.approx(30_000)
    ```

    **交互**: 500 ÷（1 − 0.3）= 714.28… 円で、1 円未満を切り上げて 715 円です。

    ```python
    def test_交互の解答() -> None:
        assert price_from_cost(500, 30) == 715
    ```

## 7.7 振り返り

- 予想は当たりましたか。2 つ目の問いで 4 倍と答えた人は、式のどこを見落としましたか
- 図の関数が「図を返すだけ」だと、何がうれしいですか。軸の範囲をテストで固定したのは、なぜですか

## 7.8 まとめ

- 経済的発注量・在庫費用・発注点・有効在庫・定期発注の発注量を関数にした
- 在庫の費用曲線を matplotlib で描き、描いたデータと軸の範囲をテストで守った

[第 8 章](08-random-and-safety-stock.md) では、乱数を使って、需要のばらつきと安全在庫、2 つの発注方式の動きを調べます。
