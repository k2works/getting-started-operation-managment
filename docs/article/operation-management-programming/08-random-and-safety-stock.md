---
type: Article
title: "第 8 章: 乱数と安全在庫"
description: "需要のばらつきに備える安全在庫、定量発注と定期発注の在庫の動き、ワークサンプリングの観測回数を、乱数と正規分布を使ってコードにする。"
tags: [article,operation-management-programming,python]
status: draft
generated: { by: claude-code, at: 2026-12-03T00:00:00Z }
---

# 第 8 章: 乱数と安全在庫

## 8.1 この章の地図

第 7 章では、1 日の需要を一定としました。実際の需要は、日によってばらつきます。この章では、ばらつきに備える **安全在庫** を計算し、乱数で作った需要で在庫を 1 日ずつ動かして、品切れが起きるかを確かめます。最後に、同じ「ばらつき」の考え方で、作業の比率を観測から推定する **ワークサンプリング** を扱います。

![定量発注方式の在庫の動き](images/ch08-inventory-simulation.png)

図は、1 日の需要が平均 20 個・標準偏差 8 個の品目を、定量発注方式（調達期間 4 日、発注量 100 個）で 90 日動かした例です。青い線が日ごとの在庫（Stock）、破線が発注点（Reorder point）、点線が安全在庫（Safety stock）です。在庫は、発注点を下回ってから入荷までの間に、安全在庫の近くまで下がります。需要が多い日が続くと、安全在庫に食い込みます。

| 項目 | 内容 |
| :--- | :--- |
| 運営管理の題材 | 需要のばらつきと安全在庫、安全係数とサービス率、定量発注と定期発注（補充点方式）の在庫の動き、ダブルビン。稼働分析、ワークサンプリングと連続観測法 |
| 新しく使う Python | `random`（乱数と種）、`statistics.NormalDist`（正規分布） |
| あわせて出てくる | `math.ceil`、関数の中で定義した関数を引数に渡す書き方、`collections.abc.Callable` |
| ファイル | 実装: `lib/chapter08/safety_stock.py`、`lib/chapter08/simulation.py`、`lib/chapter08/work_sampling.py`、`lib/chapter08/plot.py`（図）／テスト: `test/chapter08/`（自分で書くときは `practice/chapter08/`） |
| 前提 | [第 7 章](07-plotting-and-inventory.md) の発注点と定期発注の発注量。第 6 章のデータクラス |

### 式とコードの対応

| 運営管理の式・手順 | コードの名前 |
| :--- | :--- |
| 安全係数（サービス率から、正規分布で求める） | `safety_factor` |
| 安全在庫 = 安全係数 × 1 日の需要の標準偏差 × √調達期間 | `safety_stock` |
| 乱数で 1 日の需要を作る | `generate_demands` |
| 定量発注方式・定期発注方式で在庫を動かす | `simulate_fixed_quantity`、`simulate_fixed_interval` |
| 必要な観測回数 = z² × p ×（1 − p）÷ 誤差² | `required_observations` |

## 8.2 予想する

紙で答えてから、先へ進みます。1 日の需要は平均 20 個、標準偏差 5 個で、調達期間は 4 日です。

1. サービス率 95%（安全係数 1.645）の安全在庫は、何個ですか（1 個未満は切り上げ）
2. 調達期間が 4 倍の 16 日になると、安全在庫は何倍になりますか
3. ある作業者の手待ちの比率が、およそ 20% と見込まれています。誤差 ±2%、信頼度 95% で比率を推定するには、およそ何回観測すればよいですか。誤差を ±1% にすると、何倍の回数が要りますか

## 8.3 ばらつきと安全在庫の考え方

### 安全在庫と安全係数

第 7 章の発注点は「調達期間の平均の需要 + 安全在庫」でした。調達期間の需要が平均より多いと、入荷の前に品切れします。どれだけ多い場合まで備えるかを、**サービス率**（調達期間の間に品切れしない確率）で決めます。

日ごとの需要が、互いに関係なく、平均 μ・標準偏差 σ の同じ正規分布に従うとします。L 日分の需要の分散は、1 日の分散の L 倍（L × σ²）になるので、標準偏差は √L × σ です。調達期間の需要が「平均 + k × √L × σ」を超えない確率がサービス率になるように k を選び、この k を **安全係数** といいます。

$$\text{安全在庫} = k \times \sigma \times \sqrt{L}$$

| サービス率 | 90% | 95% | 99% |
| :--- | ---: | ---: | ---: |
| 安全係数 k | 1.282 | 1.645 | 2.326 |

サービス率を 95% から 99% に上げると、安全係数は 1.4 倍になります。品切れを減らすほど、在庫は急に増えます。√L が付いているので、調達期間が 4 倍になっても、安全在庫は 2 倍で済みます。ばらつきが日ごとに打ち消し合うからです。

### 定期発注の在庫の動きと補充点

定期発注方式で、発注のたびに「有効在庫を、決めた量まで埋める」方式を、**補充点方式** と呼ぶことがあります。この決めた量が補充点で、第 7 章の式（発注間隔 + 調達期間）× 1 日の需要 + 安全在庫 にあたります。定量発注方式と組み合わせ、在庫が発注点を下回ったときに補充点まで発注する **発注点・補充点方式** もあります。

**ダブルビン方式** は、同じ量の箱を 2 つ用意し、1 つ目の箱が空になったら、1 箱分を発注する方式です。2 つ目の箱の量が発注点の役目をする、定量発注方式の簡単な形で、ねじなどの安い部品に向きます。この章では、定量発注方式と補充点方式の 2 つを、乱数の需要で動かします。

### 稼働分析とワークサンプリング

作業者や機械が、作業・準備・手待ちなどに、時間をどんな割合で使っているかを調べることを **稼働分析** といいます。方法は 2 つあります。

| 方法 | やり方 | 向く場面 |
| :--- | :--- | :--- |
| **連続観測法** | 観測者が対象に付きっきりで、状態が変わるたびに時刻を記録する | 少数の対象を、細かく調べる |
| **ワークサンプリング** | ばらばらの瞬間に対象を見て、そのときの状態だけを記録する。回数の比率から、時間の比率を推定する | 多くの対象を、少ない手間で調べる |

ワークサンプリングの結果は、観測の回数が少ないと大きくぶれます。比率 p を、誤差 ±e（比率の差）、信頼度 c で推定するのに必要な観測回数は、次の式です。z は、正規分布で、平均の左右に確率 c が入る幅（95% なら約 1.96）です。

$$N = \frac{z^2 \, p (1 - p)}{e^2}$$

誤差を比率に対する割合（相対誤差）で決める書き方もあります。この章では、比率の差で決める式を使います。安全係数は「片側」（多い側だけ）、この z は「両側」（多い側と少ない側）の値なので、同じ 95% でも、1.645 と 1.96 で違います。

## 8.4 プログラミング

### 乱数と正規分布

```text
>>> import random
>>> generator = random.Random(1)
>>> generator.random()
0.13436424411240122
>>> generator.random()
0.8474337369372327
>>> random.Random(1).random()
0.13436424411240122
>>> from statistics import NormalDist
>>> NormalDist().inv_cdf(0.95)
1.6448536269514715
>>> NormalDist().cdf(1.645)
0.9500150944608786
```

- `random.Random(1)` は、乱数を作る道具（生成器）を、**種**（seed）1 で作ります。`random()` は、0 以上 1 未満の小数を返します。呼ぶたびに違う値が出ますが、同じ種で作り直すと、同じ並びが出ます。テストで同じ結果を確かめられるように、この章の関数は種を引数で受け取ります
- `generator.gauss(平均, 標準偏差)` は、正規分布に従う乱数を返します
- `NormalDist()` は、平均 0・標準偏差 1 の正規分布（標準正規分布）です。`cdf(x)` は x 以下になる確率、`inv_cdf(確率)` はその逆で、確率から x を返します

### Red と Green: 安全係数と安全在庫

`practice/chapter08/` を作り（`mkdir practice/chapter08`）、`practice/chapter08/test_safety_stock.py` にテストを書きます。

<!-- replay: imports practice/chapter08/test_safety_stock.py -->
```python
import pytest

from practice.chapter08.safety_stock import safety_factor, safety_stock
```

<!-- replay: add practice/chapter08/test_safety_stock.py -->
```python
def test_サービス率95パーセントの安全係数は約1_645() -> None:
    assert safety_factor(0.95) == pytest.approx(1.645, abs=1e-3)


def test_サービス率を上げると安全係数は大きくなる() -> None:
    assert safety_factor(0.99) == pytest.approx(2.326, abs=1e-3)


def test_サービス率50パーセントの安全係数は0() -> None:
    assert safety_factor(0.5) == 0


@pytest.mark.parametrize("level", [0.49, 1.0, 0.0])
def test_サービス率は0_5以上1未満(level: float) -> None:
    with pytest.raises(ValueError, match="0.5 以上 1 未満"):
        safety_factor(level)


def test_安全在庫は安全係数と標準偏差と調達期間の平方根の積を切り上げる() -> None:
    # 1.645 × 5 × √4 = 16.45 → 17
    assert safety_stock(0.95, 5, 4) == 17


def test_調達期間が4倍になると安全在庫はほぼ2倍() -> None:
    # 1.645 × 5 × √16 = 32.9 → 33
    assert safety_stock(0.95, 5, 16) == 33


def test_ばらつきがなければ安全在庫は0() -> None:
    assert safety_stock(0.95, 0, 4) == 0
    assert safety_stock(0.95, 5, 0) == 0


@pytest.mark.parametrize(("std", "lead_time"), [(-1, 4), (5, -1)])
def test_標準偏差と調達期間は0以上(std: float, lead_time: int) -> None:
    with pytest.raises(ValueError, match="0 以上"):
        safety_stock(0.95, std, lead_time)
```

サービス率が 50% より低いと、安全係数が負になり、平均の需要より少ない在庫で済ませることになります。この章では、50% 以上だけを扱います。

<!-- replay: run -->
```text
ModuleNotFoundError: No module named 'practice.chapter08.safety_stock'
```

`practice/chapter08/safety_stock.py` に書きます。

<!-- replay: set practice/chapter08/safety_stock.py -->
```python
"""安全在庫。需要のばらつきに備える在庫を、サービス率から決める。"""

import math
from statistics import NormalDist


def safety_factor(service_level: float) -> float:
    """安全係数。需要が正規分布に従うとき、品切れしない確率がサービス率になる値。"""
    if not 0.5 <= service_level < 1:
        raise ValueError("サービス率は 0.5 以上 1 未満でなければならない")
    return NormalDist().inv_cdf(service_level)


def safety_stock(service_level: float, demand_std: float, lead_time: int) -> int:
    """安全在庫 = 安全係数 × 1 日の需要の標準偏差 × √調達期間（切り上げ）。"""
    if demand_std < 0 or lead_time < 0:
        raise ValueError("標準偏差と調達期間は 0 以上でなければならない")
    factor = safety_factor(service_level)
    return math.ceil(factor * demand_std * math.sqrt(lead_time))
```

`math.ceil` は、小数を切り上げた整数を返します。安全在庫は、足りない側に丸めると、決めたサービス率を守れないので、切り上げます。

<!-- replay: run -->
```text
11 passed
```

### 乱数で需要を作る

次は、在庫を動かすための需要を、乱数で作ります。`practice/chapter08/test_simulation.py` を作ります。

<!-- replay: imports practice/chapter08/test_simulation.py -->
```python
import pytest

from practice.chapter08.simulation import generate_demands
```

<!-- replay: add practice/chapter08/test_simulation.py -->
```python
def test_同じ種なら同じ需要の並びになる() -> None:
    assert generate_demands(20, 5, 10, seed=1) == generate_demands(20, 5, 10, seed=1)


def test_種が違えば需要の並びも違う() -> None:
    assert generate_demands(20, 5, 10, seed=1) != generate_demands(20, 5, 10, seed=2)


def test_需要は日数分の0以上の整数() -> None:
    demands = generate_demands(2, 5, 200, seed=1)
    assert len(demands) == 200
    assert all(isinstance(d, int) and d >= 0 for d in demands)
    assert 0 in demands


def test_ばらつきがなければ需要は毎日平均() -> None:
    assert generate_demands(20, 0, 3, seed=1) == [20, 20, 20]
```

乱数の結果そのもの（何個になるか）は、テストに書きません。同じ種で同じ並びになること、範囲に入ること、ばらつきがないときの値のように、**乱数によらず決まる性質** を確かめます。3 つ目のテストは、平均 2 個・標準偏差 5 個で、負の乱数が 0 になることも確かめています。

<!-- replay: run -->
```text
ModuleNotFoundError: No module named 'practice.chapter08.simulation'
```

<!-- replay: set practice/chapter08/simulation.py -->
```python
"""在庫のシミュレーション。乱数で需要を作り、定量発注と定期発注で在庫を動かす。"""

import random


def generate_demands(mean: int, std: float, days: int, seed: int) -> list[int]:
    """1 日の需要を、正規分布の乱数で days 日分作る。負の値は 0 にする。

    同じ seed なら、同じ並びになる。
    """
    if mean < 0 or std < 0 or days < 0:
        raise ValueError("平均・標準偏差・日数は 0 以上でなければならない")
    generator = random.Random(seed)
    return [max(round(generator.gauss(mean, std)), 0) for _ in range(days)]
```

- `round` で整数にし、`max(..., 0)` で負の値を 0 にします
- `for _ in range(days)` の `_` は、「使わない名前」を表す書き方です

<!-- replay: run -->
```text
15 passed
```

### 在庫を 1 日ずつ動かす

定量発注方式と補充点方式は、「入荷 → 販売 → 発注」の 1 日の流れが同じで、**発注の決め方** だけが違います。そこで、1 日ずつ進める関数を 1 つ書き、発注の決め方を関数として渡します。テストでは、手で追える短い需要を使います。

<!-- replay: imports practice/chapter08/test_simulation.py -->
```python
import pytest

from practice.chapter08.simulation import (
    InventoryLog,
    generate_demands,
    simulate_fixed_interval,
    simulate_fixed_quantity,
)
```

<!-- replay: add practice/chapter08/test_simulation.py -->
```python
def test_定量発注は有効在庫が発注点以下になった日に発注する() -> None:
    log = simulate_fixed_quantity(
        [10, 10, 10, 10, 10],
        lead_time=2,
        initial=30,
        reorder_point=15,
        order_quantity=40,
    )
    # 2 日目の終わりに 10 個 → 発注し、4 日目の初めに 40 個が入る
    assert log == InventoryLog(stock=[20, 10, 0, 30, 20], shortage=0, orders=1)


def test_在庫が足りない分は売り逃しとして数える() -> None:
    log = simulate_fixed_quantity(
        [10, 10, 10], lead_time=2, initial=15, reorder_point=0, order_quantity=40
    )
    assert log == InventoryLog(stock=[5, 0, 0], shortage=15, orders=1)


def test_定期発注は発注間隔ごとに目標の在庫まで発注する() -> None:
    log = simulate_fixed_interval(
        [10, 10, 10, 10, 10], lead_time=1, initial=30, review_period=2, target=40
    )
    # 1・3・5 日目の終わりに、有効在庫 20 個を目標の 40 個まで埋める（20 個ずつ）
    assert log == InventoryLog(stock=[20, 30, 20, 30, 20], shortage=0, orders=3)


def test_目標に届いていれば定期発注でも発注しない() -> None:
    log = simulate_fixed_interval(
        [0, 0, 0], lead_time=1, initial=50, review_period=1, target=40
    )
    assert log == InventoryLog(stock=[50, 50, 50], shortage=0, orders=0)
```

1 つ目のテストの 3 日目に注目します。手持ちの在庫は 10 個で、発注点 15 個を下回っていますが、発注残の 40 個を足した有効在庫は 40 個なので、もう一度は発注しません（第 7 章の有効在庫）。

<!-- replay: run -->
```text
ImportError: cannot import name 'InventoryLog'
```

`practice/chapter08/simulation.py` の先頭の `import` を書き換え、データクラスと関数を足します。

<!-- replay: imports practice/chapter08/simulation.py -->
```python
"""在庫のシミュレーション。乱数で需要を作り、定量発注と定期発注で在庫を動かす。"""

import random
from collections.abc import Callable
from dataclasses import dataclass
```

<!-- replay: add practice/chapter08/simulation.py -->
```python
@dataclass(frozen=True)
class InventoryLog:
    """シミュレーションの結果。日ごとの終わりの在庫、売り逃した数、発注の回数。"""

    stock: list[int]
    shortage: int
    orders: int


def _simulate(
    demands: list[int],
    lead_time: int,
    initial: int,
    order_rule: Callable[[int, int], int],
) -> InventoryLog:
    """1 日ずつ、入荷 → 販売 → 発注 の順に進める。

    order_rule は（日、有効在庫）から発注量を返す関数。発注は lead_time 日後の
    初めに入荷する。在庫が足りない分は、売り逃しとして数える。
    """
    if lead_time < 1:
        raise ValueError("調達期間は 1 以上でなければならない")
    if initial < 0:
        raise ValueError("最初の在庫は 0 以上でなければならない")
    arrivals = [0] * (len(demands) + lead_time)
    stock, on_order, shortage, orders = initial, 0, 0, 0
    log = []
    for day, demand in enumerate(demands):
        stock += arrivals[day]
        on_order -= arrivals[day]
        sold = min(stock, demand)
        shortage += demand - sold
        stock -= sold
        quantity = order_rule(day, stock + on_order)
        if quantity > 0:
            arrivals[day + lead_time] += quantity
            on_order += quantity
            orders += 1
        log.append(stock)
    return InventoryLog(log, shortage, orders)


def simulate_fixed_quantity(
    demands: list[int],
    lead_time: int,
    initial: int,
    reorder_point: int,
    order_quantity: int,
) -> InventoryLog:
    """定量発注方式。有効在庫が発注点以下になった日に、決まった量を発注する。"""

    def rule(day: int, available: int) -> int:
        return order_quantity if available <= reorder_point else 0

    return _simulate(demands, lead_time, initial, rule)


def simulate_fixed_interval(
    demands: list[int],
    lead_time: int,
    initial: int,
    review_period: int,
    target: int,
) -> InventoryLog:
    """定期発注方式。発注間隔ごとに、有効在庫を目標の量まで埋める分を発注する。"""
    if review_period < 1:
        raise ValueError("発注間隔は 1 以上でなければならない")

    def rule(day: int, available: int) -> int:
        if day % review_period != 0:
            return 0
        return max(target - available, 0)

    return _simulate(demands, lead_time, initial, rule)
```

- `arrivals` は、日ごとの入荷の量です。`day` 日の終わりに発注した分は、`day + lead_time` 日の初めに入ります
- `Callable[[int, int], int]` は、「整数を 2 つ受け取って、整数を返す関数」という型です。関数も、数やリストと同じように、引数に渡せます
- `simulate_fixed_quantity` の中の `rule` は、関数の中で定義した関数です。外側の引数 `reorder_point` と `order_quantity` を、そのまま使えます。`rule` の `day` は、定量発注では使いませんが、2 つの方式で同じ形の関数にするために受け取ります
- `stock, on_order, shortage, orders = initial, 0, 0, 0` は、4 つの名前に、まとめて値を入れます

<!-- replay: run -->
```text
19 passed
```

### ワークサンプリング

`practice/chapter08/test_work_sampling.py` を作ります。観測の比率は乱数で決まるので、1 つの種の結果ではなく、100 個の種で試した **傾向** を確かめます。

<!-- replay: imports practice/chapter08/test_work_sampling.py -->
```python
from practice.chapter08.work_sampling import (
    required_observations,
    simulate_work_sampling,
)
```

<!-- replay: add practice/chapter08/test_work_sampling.py -->
```python
def test_観測回数は信頼度と比率と誤差から求める() -> None:
    # 1.96² × 0.2 × 0.8 ÷ 0.02² = 1536.6… → 1537
    assert required_observations(0.2, 0.02) == 1537


def test_誤差を半分にすると観測回数はおよそ4倍() -> None:
    assert required_observations(0.2, 0.01) == 6147


def test_比率が0_5のとき観測回数は最も多い() -> None:
    assert required_observations(0.5, 0.02) == 2401
    assert required_observations(0.8, 0.02) == required_observations(0.2, 0.02)


def test_観測の比率は誤差の範囲に入ることが多い() -> None:
    inside = [
        abs(simulate_work_sampling(0.2, 1537, seed=s) - 0.2) <= 0.02 for s in range(100)
    ]
    assert sum(inside) >= 90


def test_観測が少ないと比率は大きくぶれる() -> None:
    ratios = [simulate_work_sampling(0.2, 10, seed=s) for s in range(100)]
    assert max(ratios) - min(ratios) >= 0.4
```

信頼度 95% なら、100 回のうち 95 回ほどは誤差の範囲に入るはずです。ちょうど 95 回にはならないので、少しゆるめた 90 回で確かめます。

<!-- replay: run -->
```text
ModuleNotFoundError: No module named 'practice.chapter08.work_sampling'
```

<!-- replay: set practice/chapter08/work_sampling.py -->
```python
"""ワークサンプリング。瞬間の観測を重ねて、作業の比率を推定する。"""

import math
import random
from statistics import NormalDist


def required_observations(ratio: float, error: float, confidence: float = 0.95) -> int:
    """必要な観測回数 = z² × p ×（1 − p）÷ 誤差²（切り上げ）。

    z は、信頼度に対する両側の値（95% なら約 1.96）。誤差は、比率の差（0.02 は ±2%）。
    """
    if not 0 < ratio < 1:
        raise ValueError("比率は 0 より大きく 1 より小さくなければならない")
    if not 0 < error < 1 or not 0 < confidence < 1:
        raise ValueError("誤差と信頼度は 0 より大きく 1 より小さくなければならない")
    z = NormalDist().inv_cdf((1 + confidence) / 2)
    return math.ceil(z**2 * ratio * (1 - ratio) / error**2)


def simulate_work_sampling(ratio: float, observations: int, seed: int) -> float:
    """本当の比率が ratio の作業を、observations 回観測したときの、観測の比率。"""
    if not 0 <= ratio <= 1:
        raise ValueError("比率は 0 以上 1 以下でなければならない")
    if observations < 1:
        raise ValueError("観測回数は 1 以上でなければならない")
    generator = random.Random(seed)
    hits = sum(generator.random() < ratio for _ in range(observations))
    return hits / observations
```

- 両側の z は、`inv_cdf((1 + confidence) / 2)` で求めます。95% なら `inv_cdf(0.975)` で、左右に 2.5% ずつを残す値です
- `generator.random() < ratio` は、確率 `ratio` で `True` になります。`sum` は `True` を 1、`False` を 0 として数えるので、`hits` は「その作業をしていた」回数です

<!-- replay: run -->
```text
24 passed
```

### 図

図の関数は、第 7 章と同じ形です。`lib/chapter08/plot.py` は、サービス率から安全在庫と発注点（第 7 章の `reorder_point`）を決め、乱数の需要で 90 日を動かして、在庫の線と 2 本の水平線を描きます。

```python
def plot_inventory_simulation(service_percent: int, seed: int) -> Figure:
    """1 日の需要が平均 20 個・標準偏差 8 個、調達期間 4 日、発注量 100 個の図を返す。

    サービス率（パーセント）から安全在庫と発注点を決める。図の中の文字は英語にする。
    """
    demands = generate_demands(MEAN, STD, DAYS, seed)
    safety = safety_stock(service_percent / 100, STD, LEAD_TIME)
    point = reorder_point(MEAN, LEAD_TIME, safety)
    log = simulate_fixed_quantity(demands, LEAD_TIME, INITIAL, point, ORDER_QUANTITY)
    days = list(range(1, DAYS + 1))
    fig, ax = plt.subplots()
    ax.plot(days, log.stock, label="Stock")
    ax.plot([1, DAYS], [point, point], linestyle="--", label="Reorder point")
    ax.plot([1, DAYS], [safety, safety], linestyle=":", label="Safety stock")
    ax.set_xlim(1, DAYS)
    ax.set_ylim(0, 250)
    ax.set_xlabel("Day")
    ax.set_ylabel("Units in stock")
    ax.set_title(
        f"Service {service_percent}%: safety stock {safety}, "
        f"shortage {log.shortage} units"
    )
    ax.legend(loc="upper right")
    fig.tight_layout()
    plt.close(fig)
    return fig
```

図のテスト（`test/chapter08/test_plot.py`）は、種を 4 に決めて、在庫の最初の 5 日の値、2 本の水平線、題名の売り逃しの数を確かめます。種を決めれば、乱数を使う図でも、データをテストできます。

### Refactor

2 つの発注方式の違いを `rule` の中の数行に閉じ込めたので、1 日の流れ（入荷 → 販売 → 発注）は `_simulate` の 1 か所にしかありません。発注点・補充点方式を足すときも、`rule` を 1 つ書くだけです。完成形は `lib/chapter08/` で、完成形のテストには、自分で書いたものに、需要の平均・値の範囲と境界・発注残があるときの重ねての発注・信頼度 99%・結果を書き換えられないことなどのテストと、図のテストを足しています。

```bash
uv run pytest test/chapter08
```

```text
54 passed
```

### 予想の答え合わせ

次の内容を `practice/chapter08/answer.py` に保存して、`uv run python -m practice.chapter08.answer` で実行します。

```python
from lib.chapter08.safety_stock import safety_stock
from lib.chapter08.work_sampling import required_observations

print(f"安全在庫 {safety_stock(0.95, 5, 4)} 個")
print(f"調達期間 16 日 {safety_stock(0.95, 5, 16)} 個")
print(f"観測回数 {required_observations(0.2, 0.02)} 回")
print(f"誤差 ±1% {required_observations(0.2, 0.01)} 回")
```

```text
安全在庫 17 個
調達期間 16 日 33 個
観測回数 1537 回
誤差 ±1% 6147 回
```

- 1 つ目の問い: 1.645 × 5 × √4 = 16.45 なので、切り上げて 17 個です
- 2 つ目の問い: 4 倍ではなく、**およそ 2 倍**（33 個）です。√16 = 4 は √4 = 2 の 2 倍だからです。2 倍ちょうどの 34 個にならないのは、切り上げの前の 32.9 で比べるからです
- 3 つ目の問い: 1.96² × 0.2 × 0.8 ÷ 0.02² = 1,536.6… なので、1,537 回です。誤差を半分にすると、誤差は 2 乗で分母にあるので、**およそ 4 倍** の 6,147 回が要ります

### ノートブックで試す

`notebooks/ch08_random_and_safety_stock.ipynb` を開き（起動は `uv run jupyter lab --notebook-dir notebooks`）、Run All Cells で実行します。サービス率と乱数の種をスライダーで動かします。種 4 のまま、サービス率を 95% から 50% に下げると、安全在庫は 0 個になり、64 個を売り逃します。種を変えると、同じ平均と標準偏差でも、品切れが起きる日が変わります。

## 8.5 規則で言うと

1. **ばらつきに備える量は、確率で決める。** サービス率を上げるほど、必要な在庫は急に増える
2. **乱数を使う関数は、種を引数で受け取る。** テストでは、乱数によらず決まる性質と、たくさんの種での傾向を確かめる
3. **流れが同じで決め方だけが違うときは、決め方を関数として渡す**

| 混同しやすい点 | 違い（コードで言うと） |
| :--- | :--- |
| 安全係数とワークサンプリングの z | 安全係数は片側（`inv_cdf(service_level)`）、ワークサンプリングの z は両側（`inv_cdf((1 + confidence) / 2)`）です。同じ 95% でも 1.645 と 1.96 になります |
| 定量発注と補充点方式 | `simulate_fixed_quantity` の `rule` は、有効在庫を発注点と比べ、決まった量を返します。`simulate_fixed_interval` の `rule` は、日で発注するかを決め、目標との差を返します |
| サービス率と、売れた割合 | サービス率は「調達期間の間に品切れしない確率」です。品切れした日も、多くの需要には応えているので、売れた割合は、多くの場合サービス率より高くなります |
| 標準偏差と分散 | 日数分を足すときに L 倍になるのは分散です。標準偏差は √L 倍になります |

**このモデルが成り立たない場面**: 安全在庫の式は、日ごとの需要が互いに関係なく、同じ正規分布に従い、調達期間が一定だと仮定しています。週末に売れる品目のように曜日でばらつきに型があるときや、調達期間そのものがばらつくときは、この式では足りません。また、この章のシミュレーションは、品切れした分を売り逃しとし、あとで売れる（入荷待ちの注文になる）ことは考えていません。ワークサンプリングの式は、観測の瞬間を、作業の周期と関係なく選ぶことを前提にしています。

## 8.6 練習問題

| 種類 | 問題 |
| :--- | :--- |
| 想起 | 本文を閉じて、安全在庫の式と、ワークサンプリングの観測回数の式を、紙に書いてください。√L が付く理由も書いてください |
| 生成 | 定期発注の目標の在庫（補充点）=（発注間隔 + 調達期間）× 1 日の需要 + 安全在庫 を返す関数 `target_level(daily_demand, review_period, lead_time, safety)` を、第 7 章の関数を使って、テストから書いてください |
| 多様 | 1 日の需要の標準偏差が 10 個、調達期間が 9 日のとき、サービス率 99% の安全在庫を、手で計算してから確かめてください |
| 交互 | 第 7 章の復習です。1 日の需要が平均 20 個、調達期間 4 日、安全在庫 27 個のとき、発注点は何個ですか |

??? note "解答（先に自分で取り組んでから、開いてください）"

    **想起**: 8.1 の「式とコードの対応」と、8.3 の説明と見比べます。√L が付くのは、日数分を足すと分散が L 倍になるからです。

    **生成**: `reorder_point` の期間を「発注間隔 + 調達期間」にします。

    ```python
    def target_level(
        daily_demand: int, review_period: int, lead_time: int, safety: int
    ) -> int:
        return reorder_point(daily_demand, review_period + lead_time, safety)


    def test_補充点は発注間隔と調達期間の需要と安全在庫の和() -> None:
        assert target_level(20, 5, 4, 27) == 207
    ```

    **多様**: 2.326 × 10 × √9 = 69.8 なので、切り上げて 70 個です。

    ```python
    def test_多様の解答() -> None:
        assert safety_stock(0.99, 10, 9) == 70
    ```

    **交互**: 20 × 4 + 27 = 107 個です。8.1 の図の破線の高さです。

    ```python
    def test_交互の解答() -> None:
        assert reorder_point(20, 4, 27) == 107
    ```

## 8.7 振り返り

- 予想は当たりましたか。2 つ目と 3 つ目の問いで、「4 倍」と「2 倍」を取り違えた人は、どちらの式で √ と 2 乗が付いているかを確かめてください
- 乱数を使う関数のテストで、決まった値を確かめたものと、傾向を確かめたものを、それぞれ 1 つずつ挙げてください

## 8.8 まとめ

- 正規分布からサービス率に合う安全係数を求め、安全在庫を計算した
- 乱数の需要で、定量発注方式と補充点方式の在庫を 1 日ずつ動かし、発注の決め方を関数として渡した
- ワークサンプリングの観測回数を計算し、観測の比率のぶれを乱数で確かめた

第 9 章では、NumPy を使って、需要を予測します。
