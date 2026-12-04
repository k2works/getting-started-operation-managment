---
type: Article
title: "第 19 章: 組合せと配送のルート"
description: "itertools の combinations で店の組ごとの節約距離を求め、セービング法で配送のルートを作る。トラックの実車率・実働率・積載率と、DC と TC の在庫の費用と日数を比べ、物流センターと流通の情報システムを整理する。"
tags: [article,operation-management-programming,python]
status: draft
generated: { by: claude-code, at: 2026-12-03T00:00:00Z }
---

# 第 19 章: 組合せと配送のルート

## 19.1 この章の地図

第 18 章では、店をどこに出すかを考えました。この章では、店へ商品を届ける **物流** を扱います。配送センターから何軒もの店へトラックで届けるとき、どの店をどの順に回るかで、走る距離が変わります。この章では、2 つの店を 1 台で続けて回ると、別々に往復するよりどれだけ短くなるか（**節約距離**）を、店の **組合せ** ごとに求め、節約の大きい組からルートをつなぐ **セービング法** を書きます。組合せは、標準ライブラリの **`itertools`** で作ります。後半では、トラックの効率の指標と、在庫を持つセンター（DC）と持たないセンター（TC）の違いを計算します。

![セービング法で作った配送のルート](images/ch19-routes.png)

図は、配送センター（DC、原点）から 6 つの店（A〜F、かっこの中は届ける量のケース数）へ、積載量 10 ケースのトラックで届けるルートです。3 本のルートで、走る距離は合計 61.5 km です。店ごとに往復すると 88.0 km なので、26.5 km 短くなります。

| 項目 | 内容 |
| :--- | :--- |
| 運営管理の題材 | 流通の機能、物流の 5 大機能と種類、物流センターの業務、ロケーション、種まき方式と摘み取り方式、マテハン機器、一括物流、DC と TC、クロスドッキング、輸送手段とモーダルシフト、ユニットロード、3PL と共同物流、トラックの指標、運転者の時間外労働の上限、セービング法、RFID とトレーサビリティ、EOS と EDI |
| 新しく使う Python | `itertools` の `combinations` と `pairwise` |
| あわせて出てくる | `math.dist`、型の別名（`Point = tuple[float, float]`）、`is` による同じ物の比べ方、`list.remove`、`[::-1]`（逆順） |
| ファイル | 実装: `lib/chapter19/routing.py`、`lib/chapter19/logistics.py`、`lib/chapter19/plot.py`（図）／テスト: `test/chapter19/`（自分で書くときは `practice/chapter19/`） |
| 前提 | [第 15 章](15-sorting-and-scheduling.md) の `sorted` の `key`、[第 14 章](14-graph-and-pert.md) のタプルの使い方 |

### 式とコードの対応

| 運営管理の式・手順 | コードの名前 |
| :--- | :--- |
| 節約距離 s(i, j) = d(センター, i) + d(センター, j) − d(i, j) | `savings` |
| ルートの距離 = センター → 店 → … → センター | `route_length` |
| セービング法: 節約距離の大きい組から、積載量を超えない限り、ルートの端どうしをつなぐ | `savings_routes` |
| 実車率 = 実車キロ ÷ 走行キロ、実働率 = 実働日数 ÷ 実在日数、積載率 = 積んだ量 ÷ 積める量 | `loaded_ratio`、`working_ratio`、`load_factor` |
| DC と TC の、在庫の保管費と店に届くまでの日数 | `dc_tc_tradeoff` |

## 19.2 予想する

紙で答えてから、先へ進みます。

1. センター（0, 0）から、店 P（3, 0）と店 Q（3, 4）へ届けます（単位は km）。P と Q の節約距離はいくつですか
2. 店 P・Q と、店 R（−3, 0）を、別々に往復すると合計 22 km です。P → Q → R の順に 1 本で回ると、何 km 短くなりますか
3. 1 日 200 ケースを、3 日分の在庫を持つ DC（保管費は 1 ケース 1 日 1.5 円）で扱う場合と、TC で扱う場合で、1 日の保管費と、注文から店に届くまでの日数はどう違いますか。仕入先からセンターまで 3 日、センターから店まで 1 日とします

## 19.3 物流の考え方

### 流通と物流

生産者と消費者の間をつなぐのが **流通** です。流通は、所有権を移す **商流**、物を動かす **物流**、注文や在庫の情報を伝える **情報流** に分けて考えます。物流には、次の 5 つの機能（**物流の 5 大機能**）があります。

| 機能 | 内容 |
| :--- | :--- |
| 輸送 | 物を場所から場所へ動かす（センターから店への配送を含む） |
| 保管 | 物を、使う時まで置いておく |
| 荷役 | 積み込み・積み下ろし・運び入れなど、輸送と保管の間の作業 |
| 包装 | 物を守り、運びやすくする |
| 流通加工 | 値札付け、小分け、詰め合わせなど、店ですぐ売れる形にする作業 |

物流は、範囲によって、原材料を仕入れる **調達物流**、工場の中の **生産物流**、顧客へ届ける **販売物流**、使い終わった物や容器を戻す **回収物流** に分けます。

### 物流センターの中

物流センターの業務は、入荷 → 検品 → 保管 → ピッキング（注文の品をそろえる）→ 流通加工 → 出荷の流れです。商品を置く場所を、商品ごとに決めておくのが **固定ロケーション**、空いている場所に置き、場所を情報システムで管理するのが **フリーロケーション** です。

ピッキングには 2 つの方式があります。**摘み取り方式** は、店（注文）ごとに棚を回り、その店の品を摘み取ります。**種まき方式** は、全部の店の分の品をまとめて取り出し、店ごとの箱へ配ります。品目が少なく、店が多いときは種まき方式が向きます。棚や台車、コンベヤ、自動倉庫など、物を動かし保管する機械を **マテハン機器** と呼びます。

### DC と TC

**DC**（ディストリビューションセンター）は、在庫を持つセンターです。店から注文が来たら、在庫から出してすぐ届けられますが、在庫の保管費がかかります。**TC**（トランスファーセンター）は、在庫を持たないセンターで、仕入先から届いた物を、その日のうちに店ごとに仕分けて送り出します（**クロスドッキング**）。在庫は持ちませんが、仕入先から届くのを待つので、店に届くまでの日数が長くなります。TC は、仕入先が店ごとに仕分けて納める **ベンダー仕分型** と、センターで仕分ける **センター仕分型** に分かれます。

複数の仕入先の商品を、1 つのセンターでまとめて店へ届けるのが **一括物流** です。店に着くトラックの台数が減り、荷受けの手間も減ります。物流の業務をまとめて外部の専門の会社に任せるのが **3PL**（サードパーティー・ロジスティクス）、複数の会社が同じトラックやセンターを使うのが **共同物流** です。

### 輸送

輸送の手段には、トラック・鉄道・船・飛行機があります。長い距離の輸送を、トラックから鉄道や船に移すのが **モーダルシフト** で、二酸化炭素の排出と運転者の不足を減らせます。トラックが荷台ごと乗り込める船を **RORO 船** と呼びます。荷物をパレットやコンテナの単位にまとめて、荷役を機械で行えるようにすることを **ユニットロード** と呼びます。

トラックの効率は、3 つの指標で見ます。**実車率** は、走った距離のうち、荷物を積んで走った距離の割合です。帰りが空で走ると下がります。**実働率** は、使える日数のうち、実際に動いた日数の割合です。**積載率** は、積める量のうち、実際に積んだ量の割合です。

トラックの運転者の時間外労働には、年 960 時間の上限が設けられています。上限の値と対象、適用の時期は、労働基準法と関係の告示で確かめてください。

### 流通の情報システム

小売店が、仕入先への発注を、端末からオンラインで送る仕組みを **EOS**（電子発注システム）と呼びます。企業の間で、注文・出荷・請求などの取引のデータを、決まった形式でやり取りする仕組みが **EDI** です。インターネットのブラウザを使う **Web-EDI** と、XML という形式のデータを使う **XML-EDI** があります。電波で、触れずに読み書きできる荷札が **RFID** で、物がどこから来てどこへ行ったかを追いかけられること（**トレーサビリティ**）に使われます。

### セービング法

センターから何軒もの店へ届けるとき、店ごとにトラックを往復させると、走る距離が長くなります。2 つの店 i と j を 1 台で続けて回ると、往復 2 回（センター → i → センター、センター → j → センター）が、1 周（センター → i → j → センター）になります。短くなる距離が **節約距離** です。

$$s(i, j) = d(0, i) + d(0, j) - d(i, j)$$

d は距離で、0 はセンターです。**セービング法** は、次の手順でルートを作ります。

1. 店ごとに、センターとの往復のルートを作る
2. 全部の店の組の節約距離を求め、大きい順に並べる
3. 大きい順に組を見て、2 つの店が別のルートの端にあり、つないでも積載量を超えないなら、2 つのルートをつなぐ

最も短いルートを必ず見つけるわけではありませんが、簡単な計算で、短いルートが得られます。

## 19.4 プログラミング

### itertools

```text
>>> from itertools import combinations, pairwise
>>> list(combinations(["P", "Q", "R"], 2))
[('P', 'Q'), ('P', 'R'), ('Q', 'R')]
>>> list(pairwise(["DC", "P", "Q", "DC"]))
[('DC', 'P'), ('P', 'Q'), ('Q', 'DC')]
>>> import math
>>> math.dist((0, 0), (3, 4))
5.0
```

- `combinations(並び, 2)` は、並びから 2 つを選ぶ組を、すべて作ります。順番の違い（P と Q、Q と P）は 1 つと数えます。3 つの店なら 3 組、6 つの店なら 15 組です
- `pairwise(並び)` は、隣り合う 2 つの組を、前から順に作ります。ルートの区間を並べるのに使います
- `math.dist(点, 点)` は、2 つの点の間のまっすぐな距離です

### Red と Green: 節約距離とルートの距離

`practice/chapter19/` を作り、`practice/chapter19/test_routing.py` にテストを書きます。

<!-- replay: imports practice/chapter19/test_routing.py -->
```python
import pytest

from practice.chapter19.routing import route_length, savings

DEPOT = (0.0, 0.0)
STORES = {"P": (3.0, 0.0), "Q": (3.0, 4.0), "R": (-3.0, 0.0)}
DEMANDS = {"P": 2, "Q": 3, "R": 4}
```

<!-- replay: add practice/chapter19/test_routing.py -->
```python
def test_節約距離は別々に回るより一緒に回って短くなる距離() -> None:
    # P と Q: 3 + 5 − 4 = 4。Q と R: 5 + 3 − √52。P と R は 0 なので外す
    assert savings(DEPOT, STORES) == [
        (pytest.approx(4), "P", "Q"),
        (pytest.approx(8 - 52**0.5), "Q", "R"),
    ]


def test_ルートの距離は配送センターを出て戻るまで() -> None:
    assert route_length(DEPOT, STORES, ["P", "Q"]) == pytest.approx(3 + 4 + 5)
    assert route_length(DEPOT, STORES, []) == 0
```

- 節約距離は小数になるので、`pytest.approx` を、比べるタプルの中に置いています
- P と R は、センターをはさんで反対の側にあり、節約距離が 0 です。つないでも短くならないので、組から外します

<!-- replay: run -->
```text
ModuleNotFoundError: No module named 'practice.chapter19.routing'
```

<!-- replay: set practice/chapter19/routing.py -->
```python
"""配送のルート。セービング法（節約法）とルートの距離。"""

import math
from itertools import combinations, pairwise

Point = tuple[float, float]


def savings(depot: Point, stores: dict[str, Point]) -> list[tuple[float, str, str]]:
    """配送先の組ごとの節約距離 = d(センター, i) + d(センター, j) − d(i, j)。

    節約距離が正の組を、大きい順に（節約距離、i、j）で返す。
    """
    pairs = []
    for i, j in combinations(stores, 2):
        saving = (
            math.dist(depot, stores[i])
            + math.dist(depot, stores[j])
            - math.dist(stores[i], stores[j])
        )
        if saving > 0:
            pairs.append((saving, i, j))
    return sorted(pairs, key=lambda pair: pair[0], reverse=True)


def route_length(depot: Point, stores: dict[str, Point], route: list[str]) -> float:
    """センターを出て、route の順に配送先を回り、センターに戻る距離。"""
    if not route:
        return 0
    points = [depot, *(stores[name] for name in route), depot]
    return sum(math.dist(a, b) for a, b in pairwise(points))
```

- `Point = tuple[float, float]` は、型に別名を付けます。`tuple[float, float]` を何度も書かずに、点であることが名前でわかります
- `[depot, *(…), depot]` の `*` は、中の並びを広げて、リストの要素にします

<!-- replay: run -->
```text
2 passed
```

### セービング法

<!-- replay: imports practice/chapter19/test_routing.py -->
```python
import pytest

from practice.chapter19.routing import route_length, savings, savings_routes
```

<!-- replay: add practice/chapter19/test_routing.py -->
```python
def test_節約距離の大きい組から積載量の中でつなぐ() -> None:
    assert savings_routes(DEPOT, STORES, DEMANDS, capacity=5) == [["P", "Q"], ["R"]]


def test_積載量が大きければ1つのルートにつながる() -> None:
    assert savings_routes(DEPOT, STORES, DEMANDS, capacity=9) == [["P", "Q", "R"]]


def test_つなぐときはルートの向きをそろえる() -> None:
    # Q-S → [Q, S]、P-S → [Q, S, P]、Q-R は Q が先頭なので、逆向きにして R を足す
    stores = STORES | {"S": (4.0, 2.0)}
    demands = DEMANDS | {"S": 1}
    routes = savings_routes(DEPOT, stores, demands, capacity=20)
    assert routes == [["P", "S", "Q", "R"]]


def test_積載量はどの配送先の量以上() -> None:
    with pytest.raises(ValueError, match="積載量"):
        savings_routes(DEPOT, STORES, DEMANDS, capacity=3)


def test_量のない配送先はつながない() -> None:
    with pytest.raises(ValueError, match="量"):
        savings_routes(DEPOT, STORES, {"P": 2, "Q": 3}, capacity=9)
```

- 積載量 5 では、P と Q（2 + 3 = 5）はつなげますが、R（4）を足すと 9 で超えるので、R は別のルートです
- 3 つ目のテストは、ルートの向きを確かめます。Q と R をつなぐとき、Q はルート [Q, S, P] の先頭にあるので、逆向きの [P, S, Q] にして、後ろに R を足します

<!-- replay: run -->
```text
ImportError: cannot import name 'savings_routes'
```

<!-- replay: add practice/chapter19/routing.py -->
```python
def _ending_with(route: list[str], name: str) -> list[str] | None:
    """name が最後に来る向きのルート。name が端になければ None。"""
    if route[-1] == name:
        return route
    if route[0] == name:
        return route[::-1]
    return None


def savings_routes(
    depot: Point, stores: dict[str, Point], demands: dict[str, int], capacity: int
) -> list[list[str]]:
    """セービング法。配送先ごとのルートから始め、節約距離の大きい組から、
    2 つのルートの端どうしを、積載量を超えない限りつなぐ。
    """
    if set(demands) != set(stores):
        raise ValueError("配送先ごとに、量が 1 つずつなければならない")
    if any(demand > capacity for demand in demands.values()):
        raise ValueError("積載量は、どの配送先の量以上でなければならない")
    routes = [[name] for name in stores]
    for _, i, j in savings(depot, stores):
        route_i = next(route for route in routes if i in route)
        route_j = next(route for route in routes if j in route)
        if route_i is route_j:
            continue
        if sum(demands[name] for name in route_i + route_j) > capacity:
            continue
        front = _ending_with(route_i, i)
        back = _ending_with(route_j, j)
        if front is None or back is None:
            continue
        routes[routes.index(route_i)] = front + back[::-1]
        routes.remove(route_j)
    return routes
```

- `next(ジェネレーター式)` は、条件に合う最初のルートを 1 つだけ取り出します
- `route_i is route_j` は、2 つの名前が **同じリスト** を指しているかを調べます。中身が等しいかを調べる `==` とは違います。i と j がすでに同じルートにあるなら、つなぎません
- `_ending_with` で、前のルートを i が最後に来る向きに、後ろのルートを j が最後に来る向きにそろえます。後ろのルートを `[::-1]` で逆順にすると、j が先頭に来て、i と j が隣り合います
- i か j がルートの途中にあるとき、`_ending_with` は `None` を返し、その組はつなぎません

<!-- replay: run -->
```text
7 passed
```

### トラックの指標と、DC と TC

`practice/chapter19/test_logistics.py` を作ります。

<!-- replay: imports practice/chapter19/test_logistics.py -->
```python
import pytest

from practice.chapter19.logistics import (
    dc_tc_tradeoff,
    load_factor,
    loaded_ratio,
    working_ratio,
)
```

<!-- replay: add practice/chapter19/test_logistics.py -->
```python
def test_実車率は荷物を積んで走った距離の割合() -> None:
    assert loaded_ratio(loaded_km=150, total_km=200) == 0.75


def test_実働率は動いた日数の割合() -> None:
    assert working_ratio(working_days=27, available_days=30) == 0.9


def test_積載率は積んだ量の積める量に対する割合() -> None:
    assert load_factor(cargo=3.2, capacity=4) == 0.8


@pytest.mark.parametrize(("part", "whole"), [(1, 0), (-1, 10), (11, 10)])
def test_部分は0以上で全体以下_全体は正(part: float, whole: float) -> None:
    for ratio in (loaded_ratio, working_ratio, load_factor):
        with pytest.raises(ValueError, match="全体"):
            ratio(part, whole)


def test_DCは在庫を持って早く届け_TCは在庫を持たずに時間がかかる() -> None:
    result = dc_tc_tradeoff(
        daily_volume=100,
        holding_days=5,
        holding_cost=2,
        supplier_days=2,
        delivery_days=1,
    )
    # DC の在庫は 100 × 5 = 500 個で、1 日の保管費は 500 × 2 = 1000
    assert result == {"DC": (1000, 1), "TC": (0, 3)}


@pytest.mark.parametrize(
    "args", [(-1, 5, 2, 2, 1), (100, -1, 2, 2, 1), (100, 5, 2, -1, 1)]
)
def test_量と日数と費用は0以上(args: tuple[int, int, int, int, int]) -> None:
    with pytest.raises(ValueError, match="0 以上"):
        dc_tc_tradeoff(*args)
```

- 3 つの指標は、どれも「部分 ÷ 全体」なので、確かめのテストを、関数の並び `(loaded_ratio, working_ratio, load_factor)` を回して 1 つにまとめています

<!-- replay: run -->
```text
ModuleNotFoundError: No module named 'practice.chapter19.logistics'
```

<!-- replay: set practice/chapter19/logistics.py -->
```python
"""物流の指標。トラックの実車率・実働率・積載率と、DC と TC の比較。"""


def _ratio(part: float, whole: float) -> float:
    if whole <= 0 or not 0 <= part <= whole:
        raise ValueError("全体は正、部分は 0 以上で全体以下でなければならない")
    return part / whole


def loaded_ratio(loaded_km: float, total_km: float) -> float:
    """実車率 = 荷物を積んで走った距離 ÷ 走った距離の合計。"""
    return _ratio(loaded_km, total_km)


def working_ratio(working_days: float, available_days: float) -> float:
    """実働率 = 動いた日数 ÷ 使える日数（実在の日数）。"""
    return _ratio(working_days, available_days)


def load_factor(cargo: float, capacity: float) -> float:
    """積載率 = 積んだ量 ÷ 積める量。"""
    return _ratio(cargo, capacity)


def dc_tc_tradeoff(
    daily_volume: int,
    holding_days: int,
    holding_cost: float,
    supplier_days: int,
    delivery_days: int,
) -> dict[str, tuple[float, int]]:
    """DC と TC の、1 日の在庫の保管費と、注文から店に届くまでの日数。

    DC は holding_days 日分の在庫を持ち、センターから届けるだけで済む。
    TC は在庫を持たず、仕入先から届いた物を仕分けて店へ送る。
    """
    values = (daily_volume, holding_days, holding_cost, supplier_days, delivery_days)
    if any(value < 0 for value in values):
        raise ValueError("量・日数・費用は 0 以上でなければならない")
    dc_cost = daily_volume * holding_days * holding_cost
    return {
        "DC": (dc_cost, delivery_days),
        "TC": (0, supplier_days + delivery_days),
    }
```

- DC と TC の比較は、DC の在庫の量（1 日の量 × 在庫の日数）に、1 個 1 日の保管費を掛けた 1 日の保管費と、店に届くまでの日数を、組にして返します

<!-- replay: run -->
```text
17 passed
```

### 図

`lib/chapter19/plot.py` の `plot_routes(capacity)` は、例のセンターと 6 つの店（定数 `EXAMPLE_DEPOT`、`EXAMPLE_STORES`、`EXAMPLE_DEMANDS`）で、積載量 `capacity` のルートを作って描きます。

- ルートごとに、センター → 店 → … → センターの点を `ax.plot` の線で結びます。色は、ルートの順に `ROUTE_COLORS` から選びます
- `ax.set_aspect("equal")` で、横と縦の 1 km を同じ長さにし、地図の形がゆがまないようにします

図のテスト（`test/chapter19/test_plot.py`）は、ルートの線の数と通る点、店とセンターの点の数、題名のルートの数と距離の合計を確かめます。

### Refactor

距離は `math.dist` に、ルートの距離は `route_length` に、向きのそろえ方は `_ending_with` に、3 つの指標の確かめは `_ratio` にまとめています。完成形は `lib/chapter19/` で、完成形のテストには、自分で書いたものに、境界の値のテスト（ルートの途中の配送先、量と同じ積載量、全体が 0、部分が 0 や全体と同じ）と、図のテストを足しています。

```bash
uv run pytest test/chapter19
```

```text
28 passed
```

### 予想の答え合わせ

次の内容を `practice/chapter19/answer.py` に保存して、`uv run python -m practice.chapter19.answer` で実行します。

```python
from lib.chapter19.logistics import dc_tc_tradeoff
from lib.chapter19.routing import route_length, savings

depot = (0.0, 0.0)
stores = {"P": (3.0, 0.0), "Q": (3.0, 4.0), "R": (-3.0, 0.0)}
print(savings(depot, stores)[0])
print(round(22 - route_length(depot, stores, ["P", "Q", "R"]), 2))
print(dc_tc_tradeoff(200, 3, 1.5, supplier_days=3, delivery_days=1))
```

```text
(4.0, 'P', 'Q')
4.79
{'DC': (900.0, 1), 'TC': (0, 4)}
```

- 1 つ目の問い: 3 + 5 − 4 = **4 km** です
- 2 つ目の問い: 1 本で回ると 3 + 4 + √52 + 3 ≒ 17.21 km で、**約 4.79 km** 短くなります
- 3 つ目の問い: DC は在庫 600 ケースの保管費が **1 日 900 円** かかり、店には **1 日** で届きます。TC は保管費が **0** ですが、届くまで **4 日** かかります

### ノートブックで試す

`notebooks/ch19_combinations_and_delivery.ipynb` を開き（起動は `uv run jupyter lab --notebook-dir notebooks`）、Run All Cells で実行します。トラックの積載量をスライダーで動かします。積載量を増やすと、ルートの数が減り、距離の合計が短くなります。22 ケースでは、全部の店を 1 本で回ります。

## 19.5 規則で言うと

1. **一緒に回って短くなる距離の大きい組から、ルートをつなぐ**
2. **組合せは自分で繰り返しを書かず、`itertools` に作らせる**
3. **在庫を持てば早く届き、持たなければ費用は減るが時間がかかる**

| 混同しやすい点 | 違い（コードで言うと） |
| :--- | :--- |
| `combinations` と `pairwise` | `combinations` はすべての 2 つの組（順番を問わない）、`pairwise` は隣り合う組だけです |
| `is` と `==` | `is` は同じ物か、`==` は中身が等しいかを調べます |
| 実車率と積載率 | 実車率（`loaded_ratio`）は荷物を積んで走った **距離** の割合、積載率（`load_factor`）は積んだ **量** の割合です |
| DC と TC | DC は在庫を持ち（保管費がかかるが早い）、TC は在庫を持たずに仕分けるだけです（保管費はないが遅い）。`dc_tc_tradeoff` で両方を比べます |
| 種まき方式と摘み取り方式 | 種まきは品目ごとにまとめて取り出して店ごとに配り、摘み取りは店ごとに棚を回ります |

**このモデルが成り立たない場面**: 距離は 2 点の間のまっすぐな距離で、道路の形や一方通行、渋滞は考えていません。店の受け取りの時間帯の指定、運転者の労働時間、トラックの台数の上限もありません。セービング法は、最も短いルートを保証しません。DC と TC の比較は、保管費と日数だけで、仕分けの作業の費用や、欠品の起こりやすさは入れていません。

## 19.6 練習問題

| 種類 | 問題 |
| :--- | :--- |
| 想起 | 本文を閉じて、物流の 5 大機能と、DC と TC のそれぞれの長所と短所を、紙に書いてください |
| 生成 | 店ごとの注文（品目の集合）の辞書を受け取り、摘み取り方式と種まき方式の、棚を回る回数を返す関数 `picking_walks(orders)` を、テストから書いてください。摘み取りは店ごとに 1 回、種まきは品目ごとに 1 回、棚を回るとします |
| 多様 | 例の 6 つの店を、積載量 12 ケースのトラックで回ると、ルートは何本で、距離の合計は何 km ですか。予想してから確かめてください |
| 交互 | 第 18 章の復習です。人口 90 万の都市 A と、10 万の都市 B が 40 km 離れているとき、商圏分岐点は A から何 km ですか |

??? note "解答（先に自分で取り組んでから、開いてください）"

    **想起**: 19.3 の「流通と物流」と「DC と TC」と見比べます。

    **生成**: 摘み取りは店の数、種まきは、全部の店の品目を合わせた集合（`set().union(…)` は、いくつもの集合の和）の大きさです。

    ```python
    def picking_walks(orders: dict[str, set[str]]) -> dict[str, int]:
        items = set().union(*orders.values())
        return {"摘み取り": len(orders), "種まき": len(items)}


    def test_店が多く品目が少ないと種まきの回数が少ない() -> None:
        orders = {"s1": {"tea", "milk"}, "s2": {"milk"}, "s3": {"tea"}, "s4": {"tea"}}
        assert picking_walks(orders) == {"摘み取り": 4, "種まき": 2}
    ```

    **多様**: **2 本** で、**56.6 km** です。A・B・C と、D・E・F の 2 本になります。

    ```python
    def test_多様の解答() -> None:
        routes = savings_routes(EXAMPLE_DEPOT, EXAMPLE_STORES, EXAMPLE_DEMANDS, 12)
        total = sum(route_length(EXAMPLE_DEPOT, EXAMPLE_STORES, r) for r in routes)
        assert (len(routes), round(total, 1)) == (2, 56.6)
    ```

    **交互**: 40 ÷ (1 + √(10 ÷ 90)) = 40 ÷ (4 ÷ 3) = 30 km です。

    ```python
    def test_交互の解答() -> None:
        assert breaking_point(900, 100, distance=40) == 30
    ```

## 19.7 振り返り

- 予想は当たりましたか。2 つ目の問いで、Q と R の間の距離を、地図に描いて確かめてください
- `combinations` を使うと、組を作る繰り返しを書かずに済みました。第 12 章のバスケット分析で、商品の組を数えた所は、`combinations` で書き直せますか

## 19.8 まとめ

- `itertools` の `combinations` で店の組ごとの節約距離を求め、セービング法で配送のルートを作った
- 実車率・実働率・積載率を、1 つの「部分 ÷ 全体」の関数で書いた
- DC と TC の、在庫の保管費と届くまでの日数を比べた

第 20 章は第 5 部の最後の章です。売場の客単価と陳列を計算し、店舗・販売管理の到達チェックで、第 11〜20 章を振り返ります。
