---
type: Article
title: "第 18 章: 格子の計算と商圏"
description: "ライリーの法則とコンバースの商圏分岐点を計算し、NumPy の meshgrid で地図の格子の点ごとの商圏の割合を求めて imshow で塗る。建ぺい率・容積率と、店舗の面積の基準の判定を書き、まちづくり 3 法の枠組みを整理する。"
tags: [article,operation-management-programming,python]
status: draft
generated: { by: claude-code, at: 2026-12-03T00:00:00Z }
---

# 第 18 章: 格子の計算と商圏

## 18.1 この章の地図

第 5 部「店舗と物流」の最初の章です。店をどこに出すかを考えるとき、まず、その場所の買い物客がどの町へ向かうか（**商圏**）を見積もります。この章では、2 つの都市が買い物客を引き付ける力を、人口と距離で表す **ライリーの法則** と、2 つの商圏の境目である **商圏分岐点** を計算します。さらに、地図の上に細かい格子の点を並べ、点ごとに商圏の割合を求めて、色で塗ります。格子は NumPy の **`meshgrid`** で作り、色の地図は matplotlib の **`imshow`** で描きます。後半では、店を建てるときの面積の基準（建ぺい率・容積率と、大型の店舗の基準）を判定します。

![2 つの都市の商圏の地図](images/ch18-trade-area.png)

図は、人口 40 万の都市 A（原点）と、人口 10 万の都市 B（右へ 15 km）の商圏の地図です。青いほど A へ、赤いほど B へ買い物に行く人が多い場所です。黒い線は、両方へ半分ずつ向かう境目で、B を囲む円になります。2 つの都市を結ぶ線の上の境目（白い ×）が商圏分岐点で、A から 10 km の所にあります。

| 項目 | 内容 |
| :--- | :--- |
| 運営管理の題材 | 立地条件、商圏と商圏調査、ライリーの法則、コンバースの商圏分岐点、商業集積。まちづくり 3 法（都市計画法の用途地域、大規模小売店舗立地法、中心市街地活性化法）、建築基準法の建ぺい率・容積率、都市再生特別措置法、地域商店街活性化法 |
| 新しく使う Python | NumPy の `meshgrid`、matplotlib の `imshow` |
| あわせて出てくる | `np.hypot`、`np.errstate`、`contour`、`colorbar`、`*values`（いくつでも受け取る引数） |
| ファイル | 実装: `lib/chapter18/trade_area.py`、`lib/chapter18/zoning.py`、`lib/chapter18/plot.py`（図）／テスト: `test/chapter18/`（自分で書くときは `practice/chapter18/`） |
| 前提 | [第 9 章](09-numpy-and-demand-forecast.md) の NumPy の配列、[第 7 章](07-plotting-and-inventory.md) の図の描き方 |

### 式とコードの対応

| 運営管理の式 | コードの名前 |
| :--- | :--- |
| ライリーの法則: Ba ÷ Bb = (Pa ÷ Pb) × (Db ÷ Da)² | `reilly_ratio` |
| コンバースの商圏分岐点: A から = D ÷ (1 + √(Pb ÷ Pa)) | `breaking_point` |
| 地図の点ごとの A へ向かう割合 = Ba ÷ (Ba + Bb) | `reilly_share_grid` |
| 建ぺい率 = 建築面積 ÷ 敷地面積、容積率 = 延べ面積 ÷ 敷地面積 | `building_coverage_ratio`、`floor_area_ratio`、`fits_zoning` |
| 店舗面積が基準を超えるか（大規模小売店舗立地法）、床面積が基準を超えるか（大規模集客施設） | `needs_large_store_notice`、`is_large_attraction_facility` |

P は人口、D は距離、B は引き付ける買い物の量です。

## 18.2 予想する

紙で答えてから、先へ進みます。

1. 人口 10 万の都市 A と、人口 40 万の都市 B が 30 km 離れています。商圏分岐点は、A から何 km の所にありますか
2. 敷地 200 ㎡ に、建築面積 130 ㎡、延べ面積 360 ㎡ の店を建てます。建ぺい率の上限 60%、容積率の上限 200% の地域に建てられますか
3. 2 つの都市の人口が同じとき、両方へ半分ずつ向かう境目は、地図の上でどんな形になりますか

## 18.3 商圏と立地の基準

### 立地と商圏

店を出す場所の良し悪しを **立地条件** と呼びます。人口と世帯、交通（駅・道路・駐車場）、競合店、周りの商業施設などを調べます。店に客が来る範囲が **商圏** で、来店の多い近い順に、1 次商圏、2 次商圏、3 次商圏と分けます。商圏の広さと客の数は、地図の上の距離や、来店客への聞き取り（**商圏調査**）で見積もります。

店が集まる場所を **商業集積** と呼びます。自然に集まった **商店街**、複数の店が 1 つの建物に入る **共同店舗**、開発業者が計画して作り、運営する **ショッピングセンター** があります。

### ライリーの法則と商圏分岐点

**ライリーの法則**（小売引力の法則）は、2 つの都市 A と B の間にある町の買い物客が、A と B のそれぞれへどれだけ向かうかを、次の比で表します。

$$\frac{B_a}{B_b} = \frac{P_a}{P_b} \times \left( \frac{D_b}{D_a} \right)^2$$

都市の人口が多いほど、また町から近いほど、多くの客を引き付けます。距離は 2 乗で効くので、距離が 2 倍になると、引き付ける力は 4 分の 1 になります。

**コンバースの式** は、2 つの都市を結ぶ線の上で、Ba と Bb が等しくなる点（**商圏分岐点**）を求めます。上の式で比を 1 にして、Da + Db = D（都市の間の距離）として解くと、A から分岐点までの距離は次の式になります。

$$D_a = \frac{D}{1 + \sqrt{P_b \div P_a}}$$

人口の多い都市の商圏ほど広く、分岐点は人口の少ない都市の近くに来ます。

### まちづくり 3 法と建築の基準

大型の店の出店には、次の 3 つの法律（**まちづくり 3 法**）が関わります。

| 法律 | 決めること |
| :--- | :--- |
| **都市計画法** | 土地を **用途地域** などに分け、地域ごとに建てられる建物の種類を決める。床面積が 1 万 ㎡ を超える店などの **大規模集客施設** は、建てられる用途地域が限られる |
| **大規模小売店舗立地法**（大店立地法） | 店舗面積が 1,000 ㎡ を超える店を新しく作るときに、届出を求め、交通・騒音・廃棄物など周りの生活環境への配慮を求める |
| **中心市街地活性化法** | 市町村が中心市街地の活性化の基本計画を作り、国の認定を受けて、まちなかの再生を進める |

用途地域ごとの建てられる店の床面積の上限は、**建築基準法** にも定めがあります。建築基準法は、敷地の大きさに対する建物の大きさを、2 つの比で制限します。

- **建ぺい率** = 建築面積（建物を真上から見た面積）÷ 敷地面積
- **容積率** = 延べ面積（各階の床面積の合計）÷ 敷地面積

上限は、用途地域などによって決まります。ほかに、市町村がまちの機能を集める区域を決める **都市再生特別措置法**（立地適正化計画）と、商店街の活性化の事業を支える **地域商店街活性化法** があります。

法律の基準の値と対象は、改正で変わります。この章の判定の関数は、基準の値を引数（既定値つき）にしています。使うときは、法令の条文と所管の省の資料で、最新の値を確かめてください。

## 18.4 プログラミング

### meshgrid と imshow

```text
>>> import numpy as np
>>> x, y = np.meshgrid([0, 1, 2], [10, 20])
>>> x
array([[0, 1, 2],
       [0, 1, 2]])
>>> y
array([[10, 10, 10],
       [20, 20, 20]])
>>> x + y
array([[10, 11, 12],
       [20, 21, 22]])
>>> np.hypot(3, 4)
np.float64(5.0)
```

- `np.meshgrid(横の座標, 縦の座標)` は、地図の格子の点の、横の座標と縦の座標を、同じ形の 2 次元の配列で返します。行が縦の座標、列が横の座標です
- 2 つの配列の計算（`x + y`）は、同じ位置の値どうしで行います（第 9 章）。格子の点ごとの計算を、繰り返しを書かずに 1 つの式で書けます
- `np.hypot(横, 縦)` は、原点からの距離 √(横² + 縦²) です。配列を渡すと、点ごとに求めます
- `ax.imshow(2 次元の配列)` は、配列の値を色にして、マス目の画像として描きます。`origin="lower"` で 1 行目を下に置き、`extent` で座標の範囲を決めます

### Red と Green: ライリーの法則と商圏分岐点

`practice/chapter18/` を作り、`practice/chapter18/test_trade_area.py` にテストを書きます。

<!-- replay: imports practice/chapter18/test_trade_area.py -->
```python
import numpy as np
import pytest

from practice.chapter18.trade_area import breaking_point, reilly_ratio
```

<!-- replay: add practice/chapter18/test_trade_area.py -->
```python
def test_ライリーの法則は人口に比例し距離の2乗に反比例する() -> None:
    # A は人口 4 倍で、距離も 2 倍。引き付ける量は同じ
    assert reilly_ratio(400, 100, distance_a=20, distance_b=10) == 1
    assert reilly_ratio(400, 100, distance_a=10, distance_b=10) == 4


def test_商圏分岐点は人口の小さい都市の近くにある() -> None:
    assert breaking_point(400, 100, distance=30) == 20
    assert breaking_point(100, 100, distance=30) == 15


@pytest.mark.parametrize(
    "args", [(0, 100, 10, 10), (400, -1, 10, 10), (400, 100, 0, 10), (400, 100, 10, 0)]
)
def test_人口と距離は正(args: tuple[float, float, float, float]) -> None:
    with pytest.raises(ValueError, match="人口と距離"):
        reilly_ratio(*args)


@pytest.mark.parametrize("args", [(0, 100, 30), (400, 100, 0)])
def test_分岐点の人口と都市の間の距離は正(args: tuple[float, float, float]) -> None:
    with pytest.raises(ValueError, match="人口と距離"):
        breaking_point(*args)
```

- 人口の単位はそろっていれば何でもよく、ここでは千人です
- `reilly_ratio(*args)` は、タプルの 4 つの値を 4 つの引数として渡します（第 17 章）

<!-- replay: run -->
```text
ModuleNotFoundError: No module named 'practice.chapter18.trade_area'
```

<!-- replay: set practice/chapter18/trade_area.py -->
```python
"""商圏。ライリーの法則、コンバースの商圏分岐点、格子の上の商圏の割合。"""

import math


def _check_positive(*values: float) -> None:
    if any(value <= 0 for value in values):
        raise ValueError("人口と距離は正でなければならない")


def reilly_ratio(
    pop_a: float, pop_b: float, distance_a: float, distance_b: float
) -> float:
    """ライリーの法則。中間の町から A と B が引き付ける買い物の量の比 Ba ÷ Bb。

    Ba ÷ Bb = (A の人口 ÷ B の人口) × (B までの距離 ÷ A までの距離) の 2 乗。
    """
    _check_positive(pop_a, pop_b, distance_a, distance_b)
    return (pop_a / pop_b) * (distance_b / distance_a) ** 2


def breaking_point(pop_a: float, pop_b: float, distance: float) -> float:
    """コンバースの商圏分岐点。A から分岐点までの距離。

    A から = 都市の間の距離 ÷ (1 + √(B の人口 ÷ A の人口))。
    """
    _check_positive(pop_a, pop_b, distance)
    return distance / (1 + math.sqrt(pop_b / pop_a))
```

- `def _check_positive(*values)` の `*` は、引数をいくつでも受け取り、タプル `values` にまとめます。4 つでも 3 つでも、同じ関数で確かめられます

<!-- replay: run -->
```text
8 passed
```

### 格子の上の商圏

<!-- replay: imports practice/chapter18/test_trade_area.py -->
```python
import numpy as np
import pytest

from practice.chapter18.trade_area import (
    breaking_point,
    reilly_ratio,
    reilly_share_grid,
)
```

<!-- replay: add practice/chapter18/test_trade_area.py -->
```python
def test_格子の点ごとにAへ向かう割合を求める() -> None:
    xs = np.array([0.0, 20.0, 30.0])
    ys = np.array([0.0])
    share = reilly_share_grid(400, 100, (0, 0), (30, 0), xs, ys)
    assert share.shape == (1, 3)
    assert share[0].tolist() == pytest.approx([1, 0.5, 0])


def test_格子の行は縦の座標_列は横の座標() -> None:
    xs = np.array([0.0, 30.0])
    ys = np.array([0.0, 40.0])
    share = reilly_share_grid(100, 100, (0, 0), (30, 0), xs, ys)
    assert share.shape == (2, 2)
    # (30, 40) は A から 50、B から 40
    assert share[1, 1] == pytest.approx(1 / (1 + (50 / 40) ** 2))


def test_2つの都市は別の場所になければならない() -> None:
    with pytest.raises(ValueError, match="都市"):
        reilly_share_grid(100, 100, (5, 5), (5, 5), np.array([0.0]), np.array([0.0]))
```

- A の位置では割合が 1、B の位置では 0、分岐点（A から 20 km）では 0.5 です
- 2 つ目のテストは、行と列の向きを確かめます。(30, 40) は、縦の座標 40 の行（2 行目）、横の座標 30 の列（2 列目）です

<!-- replay: run -->
```text
ImportError: cannot import name 'reilly_share_grid'
```

<!-- replay: imports practice/chapter18/trade_area.py -->
```python
"""商圏。ライリーの法則、コンバースの商圏分岐点、格子の上の商圏の割合。"""

import math

import numpy as np
```

<!-- replay: add practice/chapter18/trade_area.py -->
```python
def reilly_share_grid(
    pop_a: float,
    pop_b: float,
    city_a: tuple[float, float],
    city_b: tuple[float, float],
    xs: np.ndarray,
    ys: np.ndarray,
) -> np.ndarray:
    """格子の点ごとに、買い物が A へ向かう割合 Ba ÷ (Ba + Bb)。

    行が縦の座標 ys、列が横の座標 xs の 2 次元の配列を返す。
    """
    _check_positive(pop_a, pop_b)
    if city_a == city_b:
        raise ValueError("2 つの都市は別の場所になければならない")
    x, y = np.meshgrid(xs, ys)
    distance_a = np.hypot(x - city_a[0], y - city_a[1])
    distance_b = np.hypot(x - city_b[0], y - city_b[1])
    # B の位置では distance_b が 0 になり、割合は 1 ÷ 無限大 = 0 になる
    with np.errstate(divide="ignore"):
        share: np.ndarray = 1 / (1 + (pop_b / pop_a) * (distance_a / distance_b) ** 2)
    return share
```

- A へ向かう割合は、Ba ÷ (Ba + Bb) の分母と分子を Ba で割った 1 ÷ (1 + Bb ÷ Ba) です。Bb ÷ Ba は、ライリーの法則の比の逆数です
- B の位置では B までの距離が 0 なので、0 で割ります。NumPy は、0 で割ると無限大にして警告を出します。`with np.errstate(divide="ignore"):` の中では、その警告を出しません。割合は 1 ÷ 無限大 = 0 になり、正しい値です

<!-- replay: run -->
```text
11 passed
```

### 建ぺい率と容積率

`practice/chapter18/test_zoning.py` を作ります。

<!-- replay: imports practice/chapter18/test_zoning.py -->
```python
import pytest

from practice.chapter18.zoning import (
    building_coverage_ratio,
    fits_zoning,
    floor_area_ratio,
)
```

<!-- replay: add practice/chapter18/test_zoning.py -->
```python
def test_建ぺい率は建築面積を敷地面積で割る() -> None:
    assert building_coverage_ratio(120, 200) == 0.6


def test_容積率は延べ面積を敷地面積で割る() -> None:
    assert floor_area_ratio(360, 200) == 1.8


@pytest.mark.parametrize(
    ("building", "floor", "expected"),
    [(120, 360, True), (120, 400, True), (130, 360, False), (120, 410, False)],
)
def test_建ぺい率と容積率がどちらも上限以下なら建てられる(
    building: float, floor: float, expected: bool
) -> None:
    assert fits_zoning(building, floor, 200, coverage_limit=0.6, far_limit=2.0) is (
        expected
    )


@pytest.mark.parametrize(("area", "site"), [(120, 0), (-1, 200)])
def test_敷地面積は正_面積は0以上(area: float, site: float) -> None:
    with pytest.raises(ValueError, match="面積"):
        building_coverage_ratio(area, site)
    with pytest.raises(ValueError, match="面積"):
        floor_area_ratio(area, site)


def test_建築面積は延べ面積を超えない() -> None:
    with pytest.raises(ValueError, match="延べ面積"):
        fits_zoning(150, 100, 200, coverage_limit=0.6, far_limit=2.0)
```

- 上限とちょうど同じ（建ぺい率 60%、容積率 200%）は、建てられる側に入れます

<!-- replay: run -->
```text
ModuleNotFoundError: No module named 'practice.chapter18.zoning'
```

<!-- replay: set practice/chapter18/zoning.py -->
```python
"""立地の法令の面積の基準。建ぺい率、容積率、大型の店舗の判定。

法令の基準の値は、改正で変わるので、判定の関数の引数（既定値つき）にする。
"""


def _check_site(area: float, site_area: float) -> None:
    if site_area <= 0 or area < 0:
        raise ValueError("敷地面積は正、面積は 0 以上でなければならない")


def building_coverage_ratio(building_area: float, site_area: float) -> float:
    """建ぺい率 = 建築面積 ÷ 敷地面積。"""
    _check_site(building_area, site_area)
    return building_area / site_area


def floor_area_ratio(total_floor_area: float, site_area: float) -> float:
    """容積率 = 延べ面積 ÷ 敷地面積。"""
    _check_site(total_floor_area, site_area)
    return total_floor_area / site_area


def fits_zoning(
    building_area: float,
    total_floor_area: float,
    site_area: float,
    coverage_limit: float,
    far_limit: float,
) -> bool:
    """建ぺい率と容積率が、どちらも上限以下か。"""
    if building_area > total_floor_area:
        raise ValueError("建築面積は延べ面積を超えない")
    coverage = building_coverage_ratio(building_area, site_area)
    far = floor_area_ratio(total_floor_area, site_area)
    return coverage <= coverage_limit and far <= far_limit
```

- 建築面積は 1 つの階の面積なので、すべての階の合計である延べ面積を超えません。超える入力は、どちらかの数字の誤りです

<!-- replay: run -->
```text
20 passed
```

### 店舗の面積の基準

<!-- replay: imports practice/chapter18/test_zoning.py -->
```python
import pytest

from practice.chapter18.zoning import (
    building_coverage_ratio,
    fits_zoning,
    floor_area_ratio,
    is_large_attraction_facility,
    needs_large_store_notice,
)
```

<!-- replay: add practice/chapter18/test_zoning.py -->
```python
@pytest.mark.parametrize(
    ("area", "expected"), [(999, False), (1000, False), (1001, True)]
)
def test_店舗面積が基準を超えると届出が要る(area: float, expected: bool) -> None:
    assert needs_large_store_notice(area) is expected


def test_届出の基準は引数で変えられる() -> None:
    assert needs_large_store_notice(600, threshold=500) is True


@pytest.mark.parametrize(("area", "expected"), [(10000, False), (10001, True)])
def test_床面積が基準を超えると大規模集客施設(area: float, expected: bool) -> None:
    assert is_large_attraction_facility(area) is expected


def test_面積の基準の判定は負の面積を受けない() -> None:
    with pytest.raises(ValueError, match="面積"):
        needs_large_store_notice(-1)
    with pytest.raises(ValueError, match="面積"):
        is_large_attraction_facility(-1)
```

- 「超える」なので、基準とちょうど同じ面積（1,000 ㎡、1 万 ㎡）は対象に入りません。境目の両側をテストで確かめます

<!-- replay: run -->
```text
ImportError: cannot import name 'is_large_attraction_facility'
```

<!-- replay: add practice/chapter18/zoning.py -->
```python
def _check_area(area: float) -> None:
    if area < 0:
        raise ValueError("面積は 0 以上でなければならない")


def needs_large_store_notice(store_area: float, threshold: float = 1000) -> bool:
    """店舗面積（㎡）が基準を超え、大規模小売店舗立地法の届出が要るか。"""
    _check_area(store_area)
    return store_area > threshold


def is_large_attraction_facility(floor_area: float, threshold: float = 10000) -> bool:
    """床面積（㎡）が基準を超え、大規模集客施設にあたるか。"""
    _check_area(floor_area)
    return floor_area > threshold
```

- 基準の値は `threshold: float = 1000` のように既定値つきの引数にしています。法律が改正されたら、呼ぶ側で新しい値を渡せます（第 4 章の既定値つきの引数）

<!-- replay: run -->
```text
27 passed
```

### 図

`lib/chapter18/plot.py` の `plot_trade_area(pop_a, distance)` は、A を原点、B を右へ `distance` km の所に置き、格子（定数 `GRID_X` と `GRID_Y`）の点ごとの割合を描きます。B の人口は定数 `POPULATION_B`（10 万）です。

- `np.linspace(-10, 30, 161)` は、−10 から 30 までを 161 点に等しく分けた配列で、0.25 km 刻みの格子になります
- `imshow` の `vmin=0, vmax=1` で、色の範囲を割合の 0 から 1 に固定し、`fig.colorbar` で色の目盛りを添えます
- `ax.contour(横, 縦, 配列, levels=[0.5])` は、値が 0.5 になる所を線で結びます。これが商圏の境目です

図のテスト（`test/chapter18/test_plot.py`）は、画像の大きさと色の範囲、都市と分岐点の位置、題名を確かめます。

### Refactor

人口と距離の確かめは `_check_positive` に、面積の確かめは `_check_site` と `_check_area` にまとめています。商圏の地図は、ライリーの法則の比の式をそのまま配列に当てはめていて、点ごとの繰り返しを書いていません。完成形は `lib/chapter18/` で、完成形のテストには、自分で書いたものに、境界の値のテスト（1 未満の人口と面積、軸の上にない都市、建築面積と延べ面積が同じ平屋）と、図のテストを足しています。

```bash
uv run pytest test/chapter18
```

```text
37 passed
```

### 予想の答え合わせ

次の内容を `practice/chapter18/answer.py` に保存して、`uv run python -m practice.chapter18.answer` で実行します。

```python
from lib.chapter18.trade_area import breaking_point
from lib.chapter18.zoning import building_coverage_ratio, fits_zoning, floor_area_ratio

print(breaking_point(100, 400, 30))
print(building_coverage_ratio(130, 200), floor_area_ratio(360, 200))
print(fits_zoning(130, 360, 200, coverage_limit=0.6, far_limit=2.0))
```

```text
10.0
0.65 1.8
False
```

- 1 つ目の問い: 30 ÷ (1 + √(400 ÷ 100)) = 30 ÷ 3 = **10 km** です。人口の少ない A の近くに来ます
- 2 つ目の問い: 容積率は 180% で上限の中ですが、建ぺい率が 65% で上限を超えるので、**建てられません**
- 3 つ目の問い: **2 つの都市のちょうど真ん中を通る、まっすぐな線** です。ノートブックで A の人口を 100 にして確かめます。人口が違うと、境目は人口の少ない都市を囲む円になります

### ノートブックで試す

`notebooks/ch18_grids_and_trade_area.ipynb` を開き（起動は `uv run jupyter lab --notebook-dir notebooks`）、Run All Cells で実行します。A の人口と、2 つの都市の距離をスライダーで動かします。A の人口を減らすと、B を囲む円が大きくなり、100 で直線になります。

## 18.5 規則で言うと

1. **引き付ける力は、人口に比例し、距離の 2 乗に反比例する**
2. **格子の点ごとの計算は、`meshgrid` で座標を配列にし、式を 1 回書く**
3. **法律の基準は、引数にして値を確かめてから使う**

| 混同しやすい点 | 違い（コードで言うと） |
| :--- | :--- |
| ライリーの法則と商圏分岐点 | `reilly_ratio` は中間の町で 2 つの都市が引き付ける量の比、`breaking_point` はその比が 1 になる点の A からの距離です |
| 建ぺい率と容積率 | 建ぺい率は建築面積（真上から見た面積）、容積率は延べ面積（各階の合計）を、敷地面積で割ります |
| 店舗面積の 2 つの基準 | 1,000 ㎡ 超は大規模小売店舗立地法の届出（`needs_large_store_notice`）、1 万 ㎡ 超は都市計画法の大規模集客施設（`is_large_attraction_facility`）です |
| `meshgrid` の行と列 | 行が縦の座標、列が横の座標です。`share[行, 列]` は `share[y, x]` の順です |
| `imshow` の `origin` | 既定では 1 行目が上に描かれます。地図では `origin="lower"` で、縦の座標の小さい行を下にします |

**このモデルが成り立たない場面**: ライリーの法則は、都市の魅力を人口だけで表し、距離を直線の距離にしています。実際には、道路や鉄道の通り方、店の種類と品ぞろえ、駐車場、競合店の位置で、客の流れは変わります。買い回り品と最寄り品でも、客が動く距離は違います。ここでの計算は、出店の候補を比べる最初のめやすです。

## 18.6 練習問題

| 種類 | 問題 |
| :--- | :--- |
| 想起 | 本文を閉じて、まちづくり 3 法の名前と、それぞれが決めることを、紙に書いてください |
| 生成 | 3 つ以上の都市の人口と、ある町から各都市までの距離を受け取り、町の買い物客が各都市へ向かう割合のリストを返す関数 `reilly_shares(populations, distances)` を、テストから書いてください。割合は、人口 ÷ 距離² を、合計で割ります |
| 多様 | 人口 40 万の A と 10 万の B が 30 km 離れているとき、A から 25 km（B から 5 km）の町では、A と B のどちらへ向かう客が多いですか。予想してから確かめてください |
| 交互 | 第 17 章の復習です。MTBF が 90 時間、MTTR が 10 時間の設備の可用率はいくつですか |

??? note "解答（先に自分で取り組んでから、開いてください）"

    **想起**: 18.3 の「まちづくり 3 法と建築の基準」と見比べます。

    **生成**: 都市ごとの引き付ける力を求めてから、合計で割ります。

    ```python
    def reilly_shares(populations: list[float], distances: list[float]) -> list[float]:
        forces = [p / d**2 for p, d in zip(populations, distances, strict=True)]
        return [force / sum(forces) for force in forces]


    def test_都市ごとの割合は引き付ける力の比() -> None:
        assert reilly_shares([400, 100], [20, 10]) == [0.5, 0.5]
        assert reilly_shares([100, 100, 200], [10, 10, 10]) == [0.25, 0.25, 0.5]
    ```

    **多様**: 比は 4 × (5 ÷ 25)² = 0.16 で、1 より小さいので、**B** へ向かう客が多くなります。分岐点（A から 20 km）より B の側にあるからです。

    ```python
    def test_多様の解答() -> None:
        assert round(reilly_ratio(400, 100, distance_a=25, distance_b=5), 2) == 0.16
    ```

    **交互**: 90 ÷ (90 + 10) = 0.9 です。

    ```python
    def test_交互の解答() -> None:
        assert availability(90, 10) == 0.9
    ```

## 18.7 振り返り

- 予想は当たりましたか。3 つ目の問いで、境目が円になる場合があると思っていましたか。図を見て、人口の比と円の大きさの関係を確かめてください
- `meshgrid` を使うと、地図の全部の点の計算を、繰り返しを書かずに 1 つの式で書けました。これまでの章で、2 つの値の組み合わせを全部調べた所（第 7 章の在庫の費用など）を、格子で描くとどうなりますか

## 18.8 まとめ

- ライリーの法則とコンバースの商圏分岐点を計算した
- `meshgrid` で地図の格子を作り、点ごとの商圏の割合を `imshow` で塗り、`contour` で境目を引いた
- 建ぺい率・容積率と店舗の面積の基準を、基準の値を引数にして判定した

第 19 章では、配送のルートを組み合わせで作り、トラックと物流センターの効率を計算します。
