---
type: Article
title: "第 20 章: 売場の運営と復習"
description: "客単価を 6 つの要素の掛け算に分け、どの要素を上げると客単価が多く増えるかを計算する。床からの高さで陳列の範囲を分け、棚のフェイスを売上の比で配る。店舗の設計と陳列の考え方を整理し、第 5 部の到達チェックで第 18〜20 章を確かめる。"
tags: [article,operation-management-programming,python]
status: draft
generated: { by: claude-code, at: 2026-12-03T00:00:00Z }
---

# 第 20 章: 売場の運営と復習

## 20.1 この章の地図

連載の最後の章です。第 18 章で店をどこに出すかを、第 19 章で店へどう届けるかを考えました。この章では、店の中の **売場** を扱います。お客さま 1 人が 1 回の買い物で使う金額（**客単価**）を、売場を通る・立ち寄る・見る・買うという 6 つの要素の掛け算に分け、どの要素を上げると客単価が多く増えるかを計算します。あわせて、棚のどの高さに商品を置くかと、棚の場所（**フェイス**）を商品にどう配るかを書きます。新しい Python の道具は使わず、これまでの関数・データクラス・テストの書き方で組み立てます。章の終わりに、第 5 部の **到達チェック** があります。

![立寄率と買上率の組ごとの客単価の地図](images/ch20-basket-value.png)

図は、立寄率（横）と買上率（縦）の組ごとの客単価を、色で塗った地図です。ほかの 4 つの要素は固定しています。赤い点が今の組（立寄率 0.4、買上率 0.3）で、客単価は 360 円です。白い線は、客単価が 360 円になる組をつないだものです。

| 項目 | 内容 |
| :--- | :--- |
| 運営管理の題材 | ストアコンセプト、店舗の機能、外装、開放度と透視度、動線と通路、ゾーニング、マグネット、什器、照明（光束・照度・色温度）、陳列の原則と方法、有効陳列範囲とゴールデンゾーン、縦割り陳列、フェイシング、VMD（VP・PP・IP）、ISM（客単価の 6 分解）、ISP、クロスマーチャンダイジング、スペースマネジメント、カテゴリーマネジメント |
| 新しく使う Python | なし（総合） |
| あわせて出てくる | `dataclasses.fields` と `replace`、`collections.abc.Mapping`、`math.floor` |
| ファイル | 実装: `lib/chapter20/ism.py`、`lib/chapter20/display.py`、`lib/chapter20/plot.py`（図）／テスト: `test/chapter20/`（自分で書くときは `practice/chapter20/`） |
| 前提 | [第 14 章](14-graph-and-pert.md) の変更できないデータクラス、[第 15 章](15-sorting-and-scheduling.md) の `sorted` の `key`、[第 16 章](16-tables-and-layout.md) の比で配る考え方 |

### 式とコードの対応

| 運営管理の式・手順 | コードの名前 |
| :--- | :--- |
| 客単価 = 動線長 × 立寄率 × 視認率 × 買上率 × 買上個数 × 商品単価 | `BasketFactors`、`basket_value` |
| 1 つの要素を上げたときの、客単価の増え方 | `sensitivity` |
| 床からの高さで、ゴールデンゾーン・有効陳列範囲・範囲外に分ける | `display_zone` |
| 棚のフェイスを、最低の数を配ってから、売上の比で配る | `allocate_facings` |

## 20.2 予想する

紙で答えてから、先へ進みます。

1. お客さまが 20 の売場を通り、その 4 割に立ち寄り、立ち寄った売場の商品の半分を見て、見た商品の 3 割を買います。買うときは平均 1.5 個、商品単価は 200 円です。客単価はいくらですか
2. 1 の売場で、立寄率を 0.1 上げるのと、買上率を 0.1 上げるのとでは、どちらが客単価を多く増やしますか
3. 12 フェイスの棚に、売上が 500・300・200 の 3 つの商品を置きます。どの商品にも 1 フェイスずつ配ってから、残りを売上の比で配ると、それぞれ何フェイスになりますか（端数は、大きい商品から 1 つずつ足します）

## 20.3 売場を作る

### 店舗の設計

店を作るときは、まず **ストアコンセプト**（誰に、何を、どのように売る店か）を決め、それに合わせて店の形を決めます。店舗には、商品を見せて選ばせる、お客さまを店へ引き付けて中を歩かせる、買い物を楽しくする、といった機能があります。

店の外側（**外装**）は、看板・入口・ショーウインドーなどで、通る人に店の存在と中身を伝えます。店の前面のうち、開いている部分の割合を **開放度**、外から店の中が見える度合いを **透視度** と呼びます。気軽に入れる最寄品の店は、開放度と透視度を高くし、落ち着いて選ぶ高級品の店は低めにします。

店の中では、お客さまが歩く道筋が **動線** です。お客さまの動線は長いほど多くの売場を通るので、店の奥まで歩かせるように配置を工夫します。反対に、従業員が品出しなどで歩く動線は短くします。通路には、店を大きく回る **主通路** と、売場の間に入る **副通路** があります。商品の種類ごとに売場の場所を決めることを **ゾーニング** と呼びます。

お客さまを店の奥へ引き付ける売場や商品を **マグネット** と呼びます。入口から見える正面の奥、通路の角、レジの前などに、よく売れる商品や目を引く商品を置きます。商品を置く棚や台などの道具を **什器** と呼び、ゴンドラ（両面の棚）、平台、ショーケースなどがあります。

### 照明と色

照明は、明るさを 3 つの量で表します。**光束** は、光源が出す光の量（単位はルーメン、lm）です。**照度** は、照らされる面の明るさで、面積 1 ㎡ あたりの光束です（単位はルクス、lx）。**色温度** は、光の色を表し（単位はケルビン、K）、低いと赤みのある暖かい光、高いと青みのある涼しい光になります。

店の全体を同じ明るさで照らす **全般照明** と、商品や場所を強調する **局部照明** を組み合わせます。売場ごとの推奨の照度は、照明の基準の規格（JIS Z 9110）で確かめてください。

### 陳列

陳列の原則は、商品を、見やすく、手に取りやすく、選びやすくすることです。手が届きやすく目に入りやすい高さの範囲を **有効陳列範囲** と呼び、その中で最も手に取りやすい範囲を **ゴールデンゾーン** と呼びます。どちらの高さも、出典によって幅があります。この記事では、有効陳列範囲を床から 60〜170 cm、ゴールデンゾーンを 75〜135 cm と仮定し、関数の引数で変えられるようにします。

同じ種類の商品を、棚の上から下まで縦に並べるのが **縦割り陳列** です。お客さまは棚の前を横に歩きながら、種類ごとの売場を見比べられます。棚の前面に、同じ商品が横に並ぶ列の数を **フェイス** と呼び、商品ごとにフェイスの数を決めることを **フェイシング** と呼びます。よく売れる商品にはフェイスを多く配ります。

陳列の方法には、商品を積み上げる **ジャンブル陳列**（投げ込み）、通路の端の棚で目立たせる **エンド陳列**、レジの前の **レジ前陳列** などがあります。

### VMD

商品の見せ方を、店全体で計画することを **VMD**（ビジュアルマーチャンダイジング）と呼びます。VMD では、見せる場所を 3 つに分けます。

| 種類 | 内容 |
| :--- | :--- |
| VP（ビジュアルプレゼンテーション） | 店のテーマや季節を伝える。ショーウインドーや入口の正面 |
| PP（ポイントオブセールスプレゼンテーション） | 売場の中で、商品の着こなしや使い方を見せる。棚の上やマネキン |
| IP（アイテムプレゼンテーション） | 商品を 1 つずつ、選びやすく並べる。棚やハンガー |

### ISM と ISP

店の中で、お客さまに多く買ってもらうための活動を **ISM**（インストアマーチャンダイジング）と呼びます。ISM では、客単価を次の 6 つの要素の掛け算に分け、どの要素を上げるかを考えます。

$$客単価 = 動線長 \times 立寄率 \times 視認率 \times 買上率 \times 買上個数 \times 商品単価$$

| 要素 | 意味 | 上げる方法の例 |
| :--- | :--- | :--- |
| 動線長 | 通る売場の数 | マグネットで店の奥まで歩かせる |
| 立寄率 | 通った売場のうち、立ち寄った割合 | 通路から目立つ陳列にする |
| 視認率 | 立ち寄った売場の商品のうち、見た割合 | ゴールデンゾーンに置く、POP を付ける |
| 買上率 | 見た商品のうち、買った割合 | 試食、使い方の提案 |
| 買上個数 | 1 つの商品を買う数 | まとめ買いの値引き |
| 商品単価 | 買った商品の値段 | 上位の商品を並べて見せる |

ISM の手段は、値段で引き付ける **価格主導型の ISP**（インストアプロモーション。特売、値引き、クーポンなど）と、値段以外で引き付ける **非価格主導型の ISP**（陳列、試食、POP など）に分かれます。関係のある商品を、売場の違いを越えて一緒に並べるのが **クロスマーチャンダイジング** です。たとえば、パスタの売場にパスタソースを置くと、買上個数が増えます。

### スペースマネジメントとカテゴリーマネジメント

限られた棚の場所を、商品にどう配るかを決めるのが **スペースマネジメント** です。売場の面積を分類ごとに配る **スペースアロケーション** と、棚のどこに何をいくつ並べるかを図に描く **プラノグラム** があります。フェイシングは、プラノグラムの一部です。

商品を、お客さまから見た分類（**カテゴリー**）ごとに 1 つの事業として管理し、品ぞろえ・価格・陳列・販売促進を決めることを **カテゴリーマネジメント** と呼びます。小売業と仕入先が、販売のデータを共有して一緒に進めることがあります。

## 20.4 プログラミング

### Red と Green: 客単価の 6 つの要素

`practice/chapter20/` を作り、`practice/chapter20/test_ism.py` にテストを書きます。6 つの要素を 1 つの組にまとめるために、[第 14 章](14-graph-and-pert.md) と同じ、変更できないデータクラスを使います。

<!-- replay: imports practice/chapter20/test_ism.py -->
```python
from dataclasses import FrozenInstanceError

import pytest

from practice.chapter20.ism import BasketFactors, basket_value

# 20 売場を通り、4 割に立ち寄り、半分の商品を見て、3 割を買い、1.5 個、200 円
FACTORS = BasketFactors(20, 0.4, 0.5, 0.3, 1.5, 200)
```

<!-- replay: add practice/chapter20/test_ism.py -->
```python
def test_客単価は6つの要素の掛け算() -> None:
    assert basket_value(FACTORS) == pytest.approx(360)


def test_要素は変更できない() -> None:
    with pytest.raises(FrozenInstanceError):
        FACTORS.stop_rate = 0.5  # type: ignore[misc]


@pytest.mark.parametrize(
    ("name", "value"),
    [
        ("path_length", -1),
        ("stop_rate", 1.1),
        ("view_rate", -0.1),
        ("purchase_rate", 2),
        ("items", -1),
        ("unit_price", -1),
    ],
)
def test_率は0から1_ほかは0以上(name: str, value: float) -> None:
    values = {
        "path_length": 20,
        "stop_rate": 0.4,
        "view_rate": 0.5,
        "purchase_rate": 0.3,
        "items": 1.5,
        "unit_price": 200,
    }
    with pytest.raises(ValueError, match=name):
        BasketFactors(**(values | {name: value}))
```

- 3 つ目のテストは、6 つの要素のそれぞれに、範囲の外の値を入れます。`values | {name: value}` は、辞書の 1 つの値だけを差し替えた新しい辞書です
- エラーの文に要素の名前が入ることを、`match=name` で確かめます

<!-- replay: run -->
```text
ModuleNotFoundError: No module named 'practice.chapter20.ism'
```

<!-- replay: set practice/chapter20/ism.py -->
```python
"""ISM（インストアマーチャンダイジング）。客単価の 6 つの要素と、要素ごとの感度。"""

from dataclasses import dataclass, fields, replace

RATES = ("stop_rate", "view_rate", "purchase_rate")


@dataclass(frozen=True)
class BasketFactors:
    """客単価の 6 つの要素。"""

    path_length: float  # 動線長（通る売場の数）
    stop_rate: float  # 立寄率
    view_rate: float  # 視認率
    purchase_rate: float  # 買上率
    items: float  # 買上個数
    unit_price: float  # 商品単価

    def __post_init__(self) -> None:
        for field in fields(self):
            value = getattr(self, field.name)
            upper = 1 if field.name in RATES else float("inf")
            if not 0 <= value <= upper:
                raise ValueError(
                    f"{field.name} は 0 以上 {upper} 以下でなければならない"
                )


def basket_value(factors: BasketFactors) -> float:
    """客単価 = 動線長 × 立寄率 × 視認率 × 買上率 × 買上個数 × 商品単価。"""
    return (
        factors.path_length
        * factors.stop_rate
        * factors.view_rate
        * factors.purchase_rate
        * factors.items
        * factors.unit_price
    )
```

- `fields(データクラス)` は、データクラスの項目の並びを返します。項目ごとに `field.name` で名前を取り出し、`getattr(物, 名前)` で値を取り出して、範囲を確かめます
- 3 つの率（`RATES`）は 0 から 1、ほかの 3 つは 0 以上です。上の限りのない値は、`float("inf")`（無限大）で表しています

<!-- replay: run -->
```text
8 passed
```

### 感度

客単価を上げるには、どの要素を上げるとよいでしょうか。1 つの要素だけを少し上げて、客単価がいくら増えるかを比べます。この増え方を、ここでは **感度** と呼びます。

<!-- replay: imports practice/chapter20/test_ism.py -->
```python
from dataclasses import FrozenInstanceError

import pytest

from practice.chapter20.ism import BasketFactors, basket_value, sensitivity
```

<!-- replay: add practice/chapter20/test_ism.py -->
```python
def test_感度は1つの要素を上げたときの客単価の増え方() -> None:
    # 立寄率 0.4 → 0.5 は 1.25 倍、買上率 0.3 → 0.4 は 4/3 倍
    assert sensitivity(FACTORS, "stop_rate", 0.1) == pytest.approx(90)
    assert sensitivity(FACTORS, "purchase_rate", 0.1) == pytest.approx(120)


def test_感度で率が1を超えるならエラー() -> None:
    with pytest.raises(ValueError, match="stop_rate"):
        sensitivity(FACTORS, "stop_rate", 0.7)


def test_感度は6つの要素の名前だけ() -> None:
    with pytest.raises(ValueError, match="要素"):
        sensitivity(FACTORS, "price", 10)
```

<!-- replay: run -->
```text
ImportError: cannot import name 'sensitivity'
```

<!-- replay: add practice/chapter20/ism.py -->
```python
def sensitivity(factors: BasketFactors, name: str, delta: float) -> float:
    """要素 name を delta だけ上げたときに、客単価がいくら増えるか。"""
    if name not in {field.name for field in fields(factors)}:
        raise ValueError(f"{name} は客単価の要素ではない")
    raised = replace(factors, **{name: getattr(factors, name) + delta})
    return basket_value(raised) - basket_value(factors)
```

- `replace(物, 名前=値)` は、変更できないデータクラスの、1 つの項目だけを変えた新しい物を作ります。項目の名前が変数 `name` に入っているので、`**{name: 値}` で引数の名前に広げています
- 新しい物を作るときに `__post_init__` が呼ばれるので、率が 1 を超えるとエラーになります。範囲の確かめを、もう一度書く必要はありません

<!-- replay: run -->
```text
11 passed
```

掛け算の式では、1 つの要素を上げたときの客単価の増え方は、その要素が **何割増えたか** で決まります。立寄率 0.4 → 0.5 は 1.25 倍、買上率 0.3 → 0.4 は約 1.33 倍なので、同じ 0.1 でも、もとの値の小さい買上率のほうが、客単価を多く増やします。

### 陳列の範囲

`practice/chapter20/test_display.py` を作ります。

<!-- replay: imports practice/chapter20/test_display.py -->
```python
import pytest

from practice.chapter20.display import display_zone
```

<!-- replay: add practice/chapter20/test_display.py -->
```python
@pytest.mark.parametrize(
    ("height", "zone"),
    [
        (50, "範囲外"),
        (60, "有効陳列範囲"),
        (75, "ゴールデンゾーン"),
        (135, "ゴールデンゾーン"),
        (150, "有効陳列範囲"),
        (170, "有効陳列範囲"),
        (180, "範囲外"),
    ],
)
def test_床からの高さで陳列の範囲を分ける(height: float, zone: str) -> None:
    assert display_zone(height) == zone


def test_範囲の高さは引数で変えられる() -> None:
    assert display_zone(80, golden=(85, 125)) == "有効陳列範囲"


@pytest.mark.parametrize(
    ("effective", "golden"), [((60, 170), (50, 135)), ((170, 60), (75, 135))]
)
def test_ゴールデンゾーンは有効陳列範囲の中(
    effective: tuple[float, float], golden: tuple[float, float]
) -> None:
    with pytest.raises(ValueError, match="範囲"):
        display_zone(100, effective, golden)
```

- 範囲の端（60、75、135、170 cm）は、範囲に入るとしています。端とその外側の両方をテストで確かめます

<!-- replay: run -->
```text
ModuleNotFoundError: No module named 'practice.chapter20.display'
```

<!-- replay: set practice/chapter20/display.py -->
```python
"""陳列。高さによる陳列の範囲と、売上の比によるフェイスの配分。

範囲の高さは、出典によって幅があるので、この記事の仮定として引数にする。
"""

import math
from collections.abc import Mapping


def display_zone(
    height: float,
    effective: tuple[float, float] = (60, 170),
    golden: tuple[float, float] = (75, 135),
) -> str:
    """床からの高さ（cm）が、ゴールデンゾーン・有効陳列範囲・範囲外のどれか。"""
    if not effective[0] <= golden[0] <= golden[1] <= effective[1]:
        raise ValueError("ゴールデンゾーンは、有効陳列範囲の中になければならない")
    if golden[0] <= height <= golden[1]:
        return "ゴールデンゾーン"
    if effective[0] <= height <= effective[1]:
        return "有効陳列範囲"
    return "範囲外"
```

- `a <= b <= c <= d` のように比べる式をつなぐと、全部が成り立つときだけ `True` です。ゴールデンゾーンが有効陳列範囲の中にあり、下の端が上の端以下であることを、1 つの式で確かめます

<!-- replay: run -->
```text
21 passed
```

### フェイスの配分

<!-- replay: imports practice/chapter20/test_display.py -->
```python
import pytest

from practice.chapter20.display import allocate_facings, display_zone
```

<!-- replay: add practice/chapter20/test_display.py -->
```python
def test_フェイスは最低の数を配ってから売上の比で配り_端数は大きい順に足す() -> None:
    sales = {"tea": 500, "coffee": 300, "cocoa": 200}
    # 1 つずつ配り、残り 9 を比で 4.5・2.7・1.8 → 4・2・1。残り 2 を端数の大きい順に
    assert allocate_facings(sales, total=12) == {"tea": 5, "coffee": 4, "cocoa": 3}


def test_どの商品にも最低のフェイスを配る() -> None:
    sales = {"tea": 900, "coffee": 90, "cocoa": 10}
    assert allocate_facings(sales, total=10, minimum=2) == {
        "tea": 6,
        "coffee": 2,
        "cocoa": 2,
    }


def test_配ったフェイスの合計は棚のフェイスの数() -> None:
    sales = {"a": 7, "b": 7, "c": 7}
    assert sum(allocate_facings(sales, total=10).values()) == 10


@pytest.mark.parametrize(
    ("sales", "total"),
    [({"tea": 5, "coffee": 5}, 1), ({}, 5), ({"tea": -1, "coffee": 5}, 5)],
)
def test_フェイスが足りないか売上が正しくなければ配らない(
    sales: dict[str, float], total: int
) -> None:
    with pytest.raises(ValueError, match="フェイス"):
        allocate_facings(sales, total)
```

- 売上の少ない商品でも、棚から消えないように、最低の数（`minimum`）のフェイスを配ります
- 比で配ると端数が出ます。端数を切り捨てると合計が足りなくなるので、余ったフェイスを、端数の大きい商品から 1 つずつ足します。3 つ目のテストは、売上が同じで端数も同じ場合にも、合計が棚のフェイスの数になることを確かめます

<!-- replay: run -->
```text
ImportError: cannot import name 'allocate_facings'
```

<!-- replay: add practice/chapter20/display.py -->
```python
def allocate_facings(
    sales: Mapping[str, float], total: int, minimum: int = 1
) -> dict[str, int]:
    """棚の total フェイスを、どの商品にも minimum ずつ配り、残りを売上の比で配る。

    比の端数は切り捨て、余ったフェイスを、端数の大きい商品から 1 つずつ足す。
    """
    if not sales or any(v < 0 for v in sales.values()) or sum(sales.values()) <= 0:
        raise ValueError("フェイスを配る商品があり、売上は 0 以上で合計が正")
    rest = total - minimum * len(sales)
    if rest < 0:
        raise ValueError("フェイスの数が、最低の数 × 商品の数に足りない")
    quotas = {item: rest * value / sum(sales.values()) for item, value in sales.items()}
    facings = {item: minimum + math.floor(quota) for item, quota in quotas.items()}
    left = total - sum(facings.values())
    by_fraction = sorted(
        quotas, key=lambda item: quotas[item] - math.floor(quotas[item]), reverse=True
    )
    for item in by_fraction[:left]:
        facings[item] += 1
    return facings
```

- 引数の型を `dict[str, float]` ではなく `Mapping[str, float]` にしています。`dict[str, float]` と書くと、値が整数の辞書（`{"tea": 500}`）を渡したときに、型の検査がエラーにします。読むだけの `Mapping` なら、整数の辞書も受け取れます
- `math.floor` は、小数を切り捨てた整数です
- `sorted` の `key` に端数を渡し、`reverse=True` で大きい順に並べます。端数が同じ商品は、もとの順のままです

<!-- replay: run -->
```text
27 passed
```

### 図

`lib/chapter20/plot.py` の `plot_basket_value(stop_rate, purchase_rate)` は、テストと同じ要素（定数 `BASE_FACTORS`）の、立寄率と買上率だけを動かした客単価の地図を描きます。

- 0 から 1 までの 101 個の値（定数 `RATE_GRID`）を、[第 18 章](18-grids-and-trade-area.md) と同じ `np.meshgrid` で格子にし、格子の点ごとに客単価を計算します
- 色の範囲は、立寄率と買上率がどちらも 1 のときの客単価までに固定し、スライダーを動かしても色の意味が変わらないようにします
- `ax.contour` で、今の客単価と同じ値の点を白い線で結びます

図のテスト（`test/chapter20/test_plot.py`）は、格子の大きさと四隅の客単価、今の組の印、題名の客単価、色の範囲を確かめます。

### Refactor

範囲の確かめは `__post_init__` に、1 つの項目だけを変えた物は `replace` に任せ、感度の関数は範囲を確かめ直していません。完成形は `lib/chapter20/` で、完成形のテストには、自分で書いたものに、境界の値のテスト（率 0、範囲の端のすぐ外、幅のないゴールデンゾーン、売上 0）と、図のテストを足しています。

```bash
uv run pytest test/chapter20
```

```text
39 passed
```

### 予想の答え合わせ

次の内容を `practice/chapter20/answer.py` に保存して、`uv run python -m practice.chapter20.answer` で実行します。

```python
from lib.chapter20.display import allocate_facings
from lib.chapter20.ism import BasketFactors, basket_value, sensitivity

factors = BasketFactors(20, 0.4, 0.5, 0.3, 1.5, 200)
print(round(basket_value(factors), 2))
print(round(sensitivity(factors, "stop_rate", 0.1), 2))
print(round(sensitivity(factors, "purchase_rate", 0.1), 2))
print(allocate_facings({"tea": 500, "coffee": 300, "cocoa": 200}, total=12))
```

```text
360.0
90.0
120.0
{'tea': 5, 'coffee': 4, 'cocoa': 3}
```

- 1 つ目の問い: 20 × 0.4 × 0.5 × 0.3 × 1.5 × 200 = **360 円** です
- 2 つ目の問い: 立寄率を上げると 90 円、買上率を上げると **120 円** 増えるので、**買上率** です
- 3 つ目の問い: 1 つずつ配った残りの 9 フェイスを比で配ると 4.5・2.7・1.8 で、切り捨てると 4・2・1 です。余った 2 つを端数の大きい coffee（0.7）と cocoa（0.8）に足し、**5・4・3** になります

### ノートブックで試す

`notebooks/ch20_store_review.ipynb` を開き（起動は `uv run jupyter lab --notebook-dir notebooks`）、Run All Cells で実行します。立寄率と買上率をスライダーで動かします。片方を下げても、もう片方を上げれば、白い線の上で同じ客単価に戻ることを確かめます。

## 20.5 規則で言うと

1. **客単価は掛け算なので、もとの値の小さい要素を上げると多く増える**
2. **手に取りやすい高さに、よく売れる商品を、売上に合わせた数のフェイスで置く**
3. **出典によって幅のある数値は、関数の引数にして、仮定であることを示す**

| 混同しやすい点 | 違い（コードで言うと） |
| :--- | :--- |
| 立寄率と視認率 | 立寄率（`stop_rate`）は通った **売場** のうち立ち寄った割合、視認率（`view_rate`）は立ち寄った売場の **商品** のうち見た割合です |
| 有効陳列範囲とゴールデンゾーン | ゴールデンゾーンは、有効陳列範囲の中の、さらに手に取りやすい範囲です。`display_zone` は、ゴールデンゾーンが中にないとエラーにします |
| VP・PP・IP | VP は店のテーマ、PP は売場の中の見せ場、IP は商品 1 つずつの並べ方です |
| 価格主導型と非価格主導型の ISP | 値段で引き付けるか（特売・値引き）、値段以外で引き付けるか（陳列・試食・POP）です |
| 光束と照度 | 光束は光源が出す光の量（lm）、照度は照らされる面の 1 ㎡ あたりの光束（lx）です |
| `dict` と `Mapping` | `Mapping` は読むだけの辞書の型で、値の型が少し違う辞書（整数の辞書）も受け取れます |

**このモデルが成り立たない場面**: 6 つの要素は互いに関係しないとしていますが、実際には、立寄率を上げる陳列が視認率も変えるなど、要素どうしが動き合います。感度は 1 つの要素だけを動かした値です。フェイスの配分は、売上の比だけで決め、商品の幅や、補充の手間、粗利益の違いは入れていません。陳列の範囲の高さは、この記事の仮定です。

## 20.6 練習問題

| 種類 | 問題 |
| :--- | :--- |
| 想起 | 本文を閉じて、VMD の VP・PP・IP の違いと、価格主導型と非価格主導型の ISP の例を、紙に書いてください |
| 生成 | 光束（lm）と、照らす面の面積（㎡）から、照度（lx）を返す関数 `illuminance(flux, area)` を、テストから書いてください。面積が 0 以下ならエラーにします |
| 多様 | 図の白い線の上で、立寄率が 0.6 のとき、客単価が 360 円になる買上率はいくつですか。予想してから確かめてください |
| 交互 | 第 19 章の復習です。トラックが 1 日に 200 km 走り、そのうち 150 km は荷物を積んで走りました。実車率はいくつですか |

??? note "解答（先に自分で取り組んでから、開いてください）"

    **想起**: 20.3 の「VMD」と「ISM と ISP」と見比べます。

    **生成**: 照度は、面積 1 ㎡ あたりの光束です。

    ```python
    def illuminance(flux: float, area: float) -> float:
        if area <= 0:
            raise ValueError("面積は正でなければならない")
        return flux / area


    def test_照度は面積1平方メートルあたりの光束() -> None:
        assert illuminance(4000, 10) == 400


    def test_面積が0ならエラー() -> None:
        with pytest.raises(ValueError, match="面積"):
            illuminance(4000, 0)
    ```

    **多様**: **0.2** です。ほかの要素が同じなので、立寄率 × 買上率 が 0.4 × 0.3 = 0.12 のままになる組です。

    ```python
    def test_多様の解答() -> None:
        factors = replace(BASE_FACTORS, stop_rate=0.6, purchase_rate=0.2)
        assert basket_value(factors) == pytest.approx(360)
    ```

    **交互**: 150 ÷ 200 = **0.75** です。

    ```python
    def test_交互の解答() -> None:
        assert loaded_ratio(150, 200) == 0.75
    ```

### 到達チェック

第 5 部と、連載の終わりです。ノートを閉じて、白紙に書き出してください。書けなかった項目は、該当する章に戻ります。

1. ライリーの法則の式と、商圏分岐点の求め方（[第 18 章](18-grids-and-trade-area.md)）
2. 建ぺい率と容積率の式と、店舗面積 1,000 ㎡ と床面積 1 万 ㎡ の基準が、それぞれどの法律の数字か（[第 18 章](18-grids-and-trade-area.md)）
3. DC と TC、種まき方式と摘み取り方式の、それぞれの長所と短所（[第 19 章](19-combinations-and-delivery.md)）
4. セービング法の 3 つの手順と、節約距離の式（[第 19 章](19-combinations-and-delivery.md)）
5. 客単価の 6 つの要素（この章）
6. 有効陳列範囲とゴールデンゾーンの違いと、フェイシングの考え方（この章）

??? note "解答（到達チェック）"

    1. 都市 A と B が中間の町から引き付ける量の比 = (A の人口 ÷ B の人口) × (B までの距離 ÷ A までの距離)<sup>2</sup>。商圏分岐点の A からの距離 = 2 つの都市の距離 ÷ (1 + √(B の人口 ÷ A の人口))
    2. 建ぺい率 = 建築面積 ÷ 敷地面積、容積率 = 延べ面積 ÷ 敷地面積（建築基準法）。店舗面積が 1,000 ㎡ を超える店の届出は大規模小売店舗立地法、床面積が 1 万 ㎡ を超える大規模集客施設の立地の制限は都市計画法です
    3. DC は在庫を持つので早く届けられるが、保管費がかかります。TC は在庫を持たないので保管費はかからないが、届くまでの日数が長くなります。種まき方式は品目ごとにまとめて取り出して店ごとに配り、品目が少なく店が多いときに向きます。摘み取り方式は店ごとに棚を回り、店が少なく品目が多いときに向きます
    4. 店ごとの往復のルートを作る → 全部の店の組の節約距離を大きい順に並べる → 大きい順に、2 つの店が別のルートの端にあり、積載量を超えないならつなぐ。節約距離 s(i, j) = d(0, i) + d(0, j) − d(i, j)
    5. 客単価 = 動線長 × 立寄率 × 視認率 × 買上率 × 買上個数 × 商品単価
    6. 有効陳列範囲は手が届き目に入る高さの範囲で、ゴールデンゾーンはその中の最も手に取りやすい範囲です。フェイシングは、棚の前面の列の数を商品ごとに決めることで、よく売れる商品に多く配ります

## 20.7 振り返り

- 予想は当たりましたか。2 つ目の問いで、立寄率と答えた人は、掛け算の式で「何割増えたか」を比べ直してください
- 到達チェックで書けなかった項目はどれですか。第 5 部では、格子・組合せ・データクラスという Python の道具で、店の外と中の問題を解きました。連載の 20 章で使った道具のうち、仕事で最初に使いたいものはどれですか

## 20.8 まとめ

- 客単価を 6 つの要素の掛け算に分け、1 つの要素を上げたときの増え方を、`replace` で比べた
- 陳列の範囲を高さで分け、棚のフェイスを、最低の数を配ってから売上の比で配った
- 第 5 部の到達チェックで、立地・物流・売場の計算を振り返った

これで連載は終わりです。[連載の目次](index.md) から、気になる章に戻って、ノートブックの数字を変えて試してください。
