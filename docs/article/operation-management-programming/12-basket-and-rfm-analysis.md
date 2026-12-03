---
type: Article
title: "第 12 章: バスケット分析と RFM 分析"
description: "架空の店舗の POS の明細から、一緒に買われる品目の組を支持度・信頼度・リフト値で調べ、会員ごとの最新購買日・購買頻度・購買金額で客を段階に分ける。ID-POS、CRM、FSP と、仮名加工情報の考え方も整理する。"
tags: [article,operation-management-programming,python]
status: draft
generated: { by: claude-code, at: 2026-12-03T00:00:00Z }
---

# 第 12 章: バスケット分析と RFM 分析

## 12.1 この章の地図

第 11 章では、品目ごとの売上を集計しました。この章では、同じ POS の明細を、**レシートごと** と **客ごと** にまとめ直します。レシートごとに見ると、どの品目が一緒に買われるか（**バスケット分析**）がわかり、会員 ID で客ごとに見ると、どの客が店にとって大事か（**RFM 分析**）がわかります。

![品目の組の支持度とリフト値](images/ch12-basket-rules.png)

図は、店舗の 10 品目から 2 品目を選んだ組のうち、1 か月に一度でも同じレシートに載った 90 組の点です。横は、その組が載ったレシートの割合（**支持度**、%）、縦は、一緒に買われやすさ（**リフト値**）です。最小支持度 5% の線より右に残った 22 組のうち、リフト値が 1 を超えるのは 6 組（青）で、右上の 2 つの点が、coffee と donut、bread と milk です。

| 項目 | 内容 |
| :--- | :--- |
| 運営管理の題材 | 顧客分析（ID-POS、CRM、FSP）、RFM 分析、バスケット分析（支持度・信頼度・リフト値）、関連陳列。個人情報保護法と仮名加工情報 |
| 新しく使う Python | pandas の `crosstab`、`groupby(...).agg`、`rank`、`qcut`、日付（`Timestamp`）。`itertools.permutations` |
| あわせて出てくる | 真偽値の Series の `&` と `mean`、matplotlib の `scatter` |
| ファイル | 実装: `lib/chapter12/basket.py`、`lib/chapter12/rfm.py`、`lib/chapter12/plot.py`（図）／データ: `data/store_pos.csv`／テスト: `test/chapter12/`（自分で書くときは `practice/chapter12/`） |
| 前提 | [第 11 章](11-pandas-and-abc-analysis.md) の pandas の表と `groupby`、POS の明細の読み込み |

### 式とコードの対応

| 運営管理の式・手順 | コードの名前 |
| :--- | :--- |
| レシートごとに、どの品目を買ったか（買った・買わない）の表 | `basket_table` |
| 支持度 = X と Y を両方買ったレシート ÷ 全レシート。信頼度 = 支持度 ÷ X を買ったレシートの割合。リフト値 = 信頼度 ÷ Y を買ったレシートの割合 | `basket_metrics` |
| 支持度が最小支持度以上の組を、リフト値の高い順に並べる | `association_rules` |
| 会員ごとの R（最新購買日からの日数）・F（来店の回数）・M（金額の合計） | `rfm_table` |
| R・F・M を、同じ人数ずつの段階の点にする | `rfm_scores` |

## 12.2 予想する

紙で答えてから、先へ進みます。

1. レシート 100 枚のうち、パンが載ったものが 40 枚、牛乳が 50 枚、両方が 30 枚でした。「パンを買った客は牛乳も買う」の支持度・信頼度・リフト値は、それぞれいくつですか
2. 向きを逆にした「牛乳を買った客はパンも買う」では、信頼度とリフト値は、1 と比べて変わりますか
3. 組 P は支持度 1%・リフト値 3.0、組 Q は支持度 20%・リフト値 1.5 です。売場で隣に並べる組を 1 つ選ぶなら、どちらですか

## 12.3 顧客分析の考え方

### ID-POS と CRM、FSP

第 11 章の POS の明細には、何が売れたかは記録されますが、誰が買ったかはわかりません。会員カードやポイントカードで客を見分け、POS の明細に **会員 ID** を付けたものを **ID-POS** と呼びます。この店の明細では、`member` の列が会員 ID です。

ID-POS を使うと、客ごとの買い方を追えます。客との関係を長く保ち、繰り返し来てもらうための考え方を **CRM**（Customer Relationship Management、顧客関係管理）と呼びます。新しい客を呼ぶより、今の客に繰り返し来てもらうほうが、費用が少なくて済む、という考えが元にあります。

CRM の代表的な手段が **FSP**（Frequent Shoppers Program）です。買った金額や回数に応じて客を段階に分け、上の段階の客ほど、ポイントの率や特典で優遇します。品目と同じく、客も少ない人数が売上の大部分を占めることが多いので、上位の客を手厚く扱います。

### RFM 分析

客を段階に分けるときによく使うのが、次の 3 つの指標です。

| 指標 | 意味 | この章での求め方 | よい客 |
| :--- | :--- | :--- | :--- |
| **R**（Recency） | 最新購買日。最後にいつ来たか | 基準日から、最後に来た日までの日数 | 日数が小さい |
| **F**（Frequency） | 購買頻度。何回来たか | 期間の中のレシートの枚数 | 回数が多い |
| **M**（Monetary） | 購買金額。いくら使ったか | 期間の中の金額の合計 | 金額が大きい |

3 つの指標を、それぞれ同じ人数ずつ何段階かに分け、よいほど高い点を付けます。3 段階なら、R・F・M がすべて 3 点の客が、いちばん大事な客です。F と M が高いのに R が低い客は、よく来ていたのに、最近来ていない客です。ほかの店に移りかけているかもしれないので、案内を送って呼び戻します。ABC 分析が品目に順位を付けるのに対し、RFM 分析は客に順位を付けます。

なお、第 10 章の管理図の R は「範囲」（Range）でした。この章の R は Recency で、別のものです。

### バスケット分析

レシートは、客が 1 回の買い物でかごに入れた品目の一覧です。どの品目が同じかごに入りやすいかを調べるのが **バスケット分析** です。「X を買った客は Y も買う」という組について、次の 3 つの値を求めます。$N$ は全レシートの枚数です。

$$\text{支持度} = \frac{X \text{ と } Y \text{ を両方買ったレシートの数}}{N}$$

$$\text{信頼度} = \frac{X \text{ と } Y \text{ を両方買ったレシートの数}}{X \text{ を買ったレシートの数}} = \frac{\text{支持度}}{X \text{ を買ったレシートの割合}}$$

$$\text{リフト値} = \frac{\text{信頼度}}{Y \text{ を買ったレシートの割合}}$$

- **支持度** は、その組がどれだけよく現れるかです。X と Y を入れ替えても同じです
- **信頼度** は、X を買った客のうち、Y も買った客の割合です。向きがあり、X と Y を入れ替えると変わります
- **リフト値** は、信頼度が、Y を買う客のふだんの割合の何倍かです。1 なら、X を買ったかどうかと関係なく Y は買われる（偶然と同じ）、1 より大きければ一緒に買われやすい、1 より小さければ一緒に買われにくい、という意味です。X と Y を入れ替えても同じです

リフト値の高い組は、売場で隣に並べる（**関連陳列**）、部門をまたいで組み合わせて売る（クロスマーチャンダイジング）、片方を値引きしてもう片方も買ってもらう、といった施策の候補になります。

ただし、ほとんど現れない組は、たまたま数回一緒に買われただけでも、リフト値が大きく出ます。そこで、支持度が一定の値（**最小支持度**）より小さい組は、はじめから外して考えます。

### 個人情報と仮名加工情報

ID-POS の会員の情報は、氏名や住所と結び付けられる **個人情報** で、個人情報保護法のもとで扱います。法律には、分析に使いやすくするために、個人情報を加工した情報の区分があります。

| 区分 | 加工の程度 | 主な使い方 |
| :--- | :--- | :--- |
| **仮名加工情報** | ほかの情報と照らし合わせない限り、特定の個人を識別できないように加工する（氏名を ID に置き換える、など） | 主に事業者の中での分析 |
| **匿名加工情報** | 特定の個人を識別できず、元の個人情報に戻せないように加工する | 決められた手続きのもとで、ほかの事業者に提供できる |

この章の会員 ID（M001 など）は、氏名を持たない架空の連番です。実際のデータを扱うときは、定義や守るべき義務、改正の時期を、個人情報保護委員会が公開している法令やガイドラインで確かめてください（この記事を書いた環境からは、一次情報を確かめられませんでした）。

## 12.4 プログラミング

### レシートと品目の表

```text
>>> import pandas as pd
>>> pos = pd.DataFrame(
...     {"receipt": ["R1", "R1", "R2", "R3"], "item": ["milk", "bread", "milk", "bread"]}
... )
>>> pd.crosstab(pos["receipt"], pos["item"])
item     bread  milk
receipt
R1           1     1
R2           0     1
R3           1     0
>>> baskets = pd.crosstab(pos["receipt"], pos["item"]) > 0
>>> baskets
item     bread   milk
receipt
R1        True   True
R2       False   True
R3        True  False
>>> baskets["milk"] & baskets["bread"]
receipt
R1     True
R2    False
R3    False
dtype: bool
>>> (baskets["milk"] & baskets["bread"]).mean()
0.3333333333333333
```

- `pd.crosstab(行, 列)` は、2 つの列の値の組み合わせごとに、行の数を数えた表（クロス集計表）を作ります。レシートを行、品目を列にすると、各レシートで、その品目の明細が何行あったかになります
- `> 0` で、数を「買った・買わない」の真偽値にします
- 真偽値の Series どうしの `&` は、要素ごとの「かつ」です（`and` は使えません）。`mean()` は `True` を 1、`False` を 0 として平均するので、`True` の割合になります

### Red と Green: 支持度・信頼度・リフト値

`practice/chapter12/` を作り、`practice/chapter12/test_basket.py` にテストを書きます。4 枚のレシートの、手で数えられる明細を使います。

<!-- replay: imports practice/chapter12/test_basket.py -->
```python
import pandas as pd
import pytest

from practice.chapter12.basket import basket_metrics, basket_table

POS = pd.DataFrame(
    {
        "receipt": ["R1", "R1", "R2", "R3", "R3", "R3", "R4"],
        "item": ["milk", "bread", "milk", "bread", "milk", "tea", "tea"],
    }
)
```

<!-- replay: add practice/chapter12/test_basket.py -->
```python
def test_レシートごとに買った品目の表を作る() -> None:
    baskets = basket_table(POS)
    assert baskets.index.tolist() == ["R1", "R2", "R3", "R4"]
    assert baskets.loc["R1"].to_dict() == {"bread": True, "milk": True, "tea": False}
    assert baskets.loc["R4"].to_dict() == {"bread": False, "milk": False, "tea": True}


def test_同じ品目を2行買っても1回と数える() -> None:
    twice = pd.DataFrame({"receipt": ["R1", "R1"], "item": ["milk", "milk"]})
    assert basket_table(twice).loc["R1", "milk"]


def test_支持度と信頼度とリフト値() -> None:
    # 4 枚のうち、牛乳は 3 枚、パンは 2 枚、両方は 2 枚
    metrics = basket_metrics(basket_table(POS), "milk", "bread")
    assert metrics["support"] == pytest.approx(2 / 4)
    assert metrics["confidence"] == pytest.approx(2 / 3)
    assert metrics["lift"] == pytest.approx((2 / 3) / (2 / 4))


def test_向きを逆にすると信頼度は変わりリフト値は変わらない() -> None:
    baskets = basket_table(POS)
    forward = basket_metrics(baskets, "milk", "bread")
    backward = basket_metrics(baskets, "bread", "milk")
    assert backward["support"] == pytest.approx(forward["support"])
    assert backward["confidence"] == pytest.approx(1)
    assert backward["lift"] == pytest.approx(forward["lift"])


def test_リフト値が1なら偶然と同じ_1未満なら一緒に買われにくい() -> None:
    baskets = basket_table(POS)
    assert basket_metrics(baskets, "bread", "tea")["lift"] == pytest.approx(1)
    assert basket_metrics(baskets, "milk", "tea")["lift"] == pytest.approx(2 / 3)


@pytest.mark.parametrize(("x", "y"), [("milk", "milk"), ("milk", "coffee")])
def test_品目は表にある違う2品目にする(x: str, y: str) -> None:
    with pytest.raises(ValueError, match="品目"):
        basket_metrics(basket_table(POS), x, y)
```

- 牛乳は R1・R2・R3 の 3 枚、パンは R1・R3 の 2 枚、両方は R1・R3 の 2 枚です。支持度は 2 ÷ 4、牛乳からパンへの信頼度は 2 ÷ 3 です
- パンと紅茶は R3 の 1 枚だけで一緒に買われています。信頼度は 1 ÷ 2、紅茶のふだんの割合も 2 ÷ 4 なので、リフト値は 1（偶然と同じ）です
- 同じ品目どうしの組と、表にない品目は、エラーにします

<!-- replay: run -->
```text
ModuleNotFoundError: No module named 'practice.chapter12.basket'
```

`practice/chapter12/basket.py` に書きます。

<!-- replay: set practice/chapter12/basket.py -->
```python
"""バスケット分析。一緒に買われる品目の組の、支持度・信頼度・リフト値。"""

import pandas as pd


def basket_table(pos: pd.DataFrame) -> pd.DataFrame:
    """レシートを行、品目を列にし、その品目を買ったかどうか（真偽値）を並べた表。"""
    return pd.crosstab(pos["receipt"], pos["item"]) > 0


def basket_metrics(baskets: pd.DataFrame, x: str, y: str) -> dict[str, float]:
    """「x を買った客は y も買う」の支持度・信頼度・リフト値。"""
    if x == y or x not in baskets or y not in baskets:
        raise ValueError("品目は、表にある違う 2 品目にする")
    support = (baskets[x] & baskets[y]).mean()
    confidence = support / baskets[x].mean()
    lift = confidence / baskets[y].mean()
    return {"support": support, "confidence": confidence, "lift": lift}
```

- `x not in baskets` は、表の列の名前に `x` があるかどうかを調べます
- 信頼度とリフト値は、式のとおり、支持度と各品目の割合（`mean()`）の割り算で求めます

<!-- replay: run -->
```text
7 passed
```

### 品目の組を並べる

店の 10 品目から、向きのある 2 品目の組を全部作り、最小支持度で絞って、リフト値の高い順に並べます。組を作るのには、標準ライブラリの `itertools.permutations` を使います。

```text
>>> from itertools import permutations
>>> list(permutations(["bread", "milk", "tea"], 2))
[('bread', 'milk'), ('bread', 'tea'), ('milk', 'bread'), ('milk', 'tea'), ('tea', 'bread'), ('tea', 'milk')]
```

`permutations(並び, 2)` は、違う 2 つを選んで並べた組（順列）を、すべて返します。`("bread", "milk")` と `("milk", "bread")` の両方が出てくるので、信頼度の 2 つの向きを、どちらも調べられます。

<!-- replay: imports practice/chapter12/test_basket.py -->
```python
import pandas as pd
import pytest

from practice.chapter12.basket import association_rules, basket_metrics, basket_table
```

<!-- replay: add practice/chapter12/test_basket.py -->
```python
def test_最小支持度以上の組を_リフト値の高い順に並べる() -> None:
    rules = association_rules(basket_table(POS), min_support=0.25)
    assert rules.columns.tolist() == ["x", "y", "support", "confidence", "lift"]
    assert rules["lift"].tolist() == pytest.approx([4 / 3, 4 / 3, 1, 1, 2 / 3, 2 / 3])


def test_最小支持度とちょうど同じ組は残す() -> None:
    rules = association_rules(basket_table(POS), min_support=0.5)
    pairs = set(zip(rules["x"], rules["y"], strict=True))
    assert pairs == {("milk", "bread"), ("bread", "milk")}


@pytest.mark.parametrize("min_support", [0, 1.1])
def test_最小支持度は0より大きく1以下(min_support: float) -> None:
    with pytest.raises(ValueError, match="最小支持度"):
        association_rules(basket_table(POS), min_support)


def test_品目が1つしかなければ組はない() -> None:
    only_milk = pd.DataFrame({"receipt": ["R1"], "item": ["milk"]})
    assert association_rules(basket_table(only_milk), min_support=0.1).empty
```

- 4 枚のレシートの 3 品目では、6 つの組がすべて支持度 1 ÷ 4 以上です。リフト値は、牛乳とパンが 4/3、パンと紅茶が 1、牛乳と紅茶が 2/3 で、向きが 2 つずつあります
- 支持度が最小支持度とちょうど同じ組は残します
- `zip(..., strict=True)` は、2 つの列の長さが違えばエラーにする `zip` です

<!-- replay: run -->
```text
ImportError: cannot import name 'association_rules'
```

<!-- replay: imports practice/chapter12/basket.py -->
```python
"""バスケット分析。一緒に買われる品目の組の、支持度・信頼度・リフト値。"""

from itertools import permutations

import pandas as pd
```

<!-- replay: add practice/chapter12/basket.py -->
```python
def association_rules(baskets: pd.DataFrame, min_support: float) -> pd.DataFrame:
    """支持度が min_support 以上の品目の組を、リフト値の高い順に並べた表。"""
    if not 0 < min_support <= 1:
        raise ValueError("最小支持度は 0 より大きく 1 以下にする")
    rows = [
        (x, y, *basket_metrics(baskets, x, y).values())
        for x, y in permutations(baskets.columns, 2)
    ]
    rules = pd.DataFrame(rows, columns=["x", "y", "support", "confidence", "lift"])
    kept = rules[rules["support"] >= min_support]
    ordered = kept.sort_values("lift", ascending=False, kind="stable")
    return ordered.reset_index(drop=True)
```

- 組ごとの値は、`basket_metrics` の辞書の値を `*` で並べて、タプルにします。列の名前を `columns` で渡すので、組が 1 つもなくても、列のある空の表になります
- `rules[rules["support"] >= min_support]` で、最小支持度以上の行だけを残します
- `kind="stable"` は、リフト値が同じ行の並びを、元の並びのままにする指定です。`reset_index(drop=True)` は、行の名前を 0 から振り直します

<!-- replay: run -->
```text
12 passed
```

### 会員ごとの R・F・M

```text
>>> pos = pd.DataFrame(
...     {"receipt": ["R1", "R2", "R3"], "member": ["M1", "M2", "M1"],
...      "date": ["2025-11-01", "2025-11-10", "2025-11-20"], "amount": [380, 300, 400]}
... )
>>> pos.groupby("member").agg(
...     last=("date", "max"), frequency=("receipt", "nunique"), monetary=("amount", "sum")
... )
              last  frequency  monetary
member
M1      2025-11-20          2       780
M2      2025-11-10          1       300
>>> pd.Timestamp("2025-12-01") - pd.Timestamp("2025-11-20")
Timedelta('11 days 00:00:00')
>>> (pd.Timestamp("2025-12-01") - pd.Timestamp("2025-11-20")).days
11
```

- `groupby(...).agg(新しい列の名前=(元の列, 集計の方法), ...)` は、まとまりごとに、列ごとに違う集計をして、1 つの表にします。日付は `"2025-11-20"` の形の文字列なので、`max` で最も新しい日が取れます
- `pd.Timestamp` は日時です。2 つの日時の差は `Timedelta`（時間の長さ）になり、`.days` で日数を取り出せます。列ごとに求めるときは、`pd.to_datetime` で列を日時にし、差の列の `.dt.days` で日数にします

`practice/chapter12/test_rfm.py` にテストを書きます。

<!-- replay: imports practice/chapter12/test_rfm.py -->
```python
import pandas as pd
import pytest

from practice.chapter12.rfm import rfm_table

POS = pd.DataFrame(
    {
        "receipt": ["R1", "R1", "R2", "R3", "R4"],
        "date": ["2025-11-01", "2025-11-01", "2025-11-10", "2025-11-20", "2025-11-25"],
        "member": pd.array(["M1", "M1", "M2", "M1", None], dtype="string"),
        "amount": [200, 180, 300, 400, 280],
    }
)
```

<!-- replay: add practice/chapter12/test_rfm.py -->
```python
def test_会員ごとに最新購買日からの日数と回数と金額を求める() -> None:
    table = rfm_table(POS, today="2025-12-01")
    assert table.index.tolist() == ["M1", "M2"]
    assert table.loc["M1"].to_dict() == {
        "recency": 11,
        "frequency": 2,
        "monetary": 780,
    }
    assert table.loc["M2"].to_dict() == {
        "recency": 21,
        "frequency": 1,
        "monetary": 300,
    }


def test_会員でない客は数えない() -> None:
    assert len(rfm_table(POS, today="2025-12-01")) == 2


def test_最新購買日より前の日は基準日にできない() -> None:
    with pytest.raises(ValueError, match="基準日"):
        rfm_table(POS, today="2025-11-24")
```

- M1 は 11 月 1 日（2 品目で 1 枚）と 20 日に来ています。来店は 2 回、金額は 200 + 180 + 400 = 780 円、12 月 1 日から見た最新購買日までは 11 日です
- R4 は会員でない客（`None`）なので、数えません
- 明細の最後の日より前の日を基準日にすると、日数が負になる会員が出るかもしれないので、エラーにします

<!-- replay: run -->
```text
ModuleNotFoundError: No module named 'practice.chapter12.rfm'
```

<!-- replay: set practice/chapter12/rfm.py -->
```python
"""RFM 分析。会員ごとの最新購買日・購買頻度・購買金額と、その段階の点。"""

import pandas as pd


def rfm_table(pos: pd.DataFrame, today: str) -> pd.DataFrame:
    """会員ごとの R（today までの日数）、F（来店の回数）、M（金額の合計）。"""
    if pd.to_datetime(pos["date"]).max() > pd.Timestamp(today):
        raise ValueError("基準日は、明細の最後の日以後にする")
    members = pos.dropna(subset=["member"])
    grouped = members.groupby("member").agg(
        last=("date", "max"),
        frequency=("receipt", "nunique"),
        monetary=("amount", "sum"),
    )
    recency = (pd.Timestamp(today) - pd.to_datetime(grouped["last"])).dt.days
    return pd.DataFrame(
        {
            "recency": recency,
            "frequency": grouped["frequency"],
            "monetary": grouped["monetary"],
        }
    )
```

- `dropna(subset=["member"])` は、会員 ID が欠けた行（会員でない客）を取り除きます

<!-- replay: run -->
```text
15 passed
```

### 段階の点を付ける

```text
>>> values = pd.Series([30, 10, 20, 10], index=["P", "Q", "R", "S"])
>>> values.rank(method="first")
P    4.0
Q    1.0
R    3.0
S    2.0
dtype: float64
>>> pd.qcut(values.rank(method="first"), 2, labels=[1, 2])
P    2
Q    1
R    2
S    1
dtype: category
Categories (2, int64): [1 < 2]
```

- `rank` は、小さいほうからの順位です。`method="first"` は、同じ値（Q と S の 10）に、表の並びの順で別の順位を付けます
- `pd.qcut(値, 段階の数, labels=点)` は、値を、同じ個数ずつの段階に分けます。順位を分けるので、同じ値が多くても、どの段階も同じ人数になります

<!-- replay: imports practice/chapter12/test_rfm.py -->
```python
import pandas as pd
import pytest

from practice.chapter12.rfm import rfm_scores, rfm_table
```

<!-- replay: add practice/chapter12/test_rfm.py -->
```python
TABLE = pd.DataFrame(
    {
        "recency": [1, 30, 5, 12, 2, 20],
        "frequency": [9, 1, 4, 2, 6, 3],
        "monetary": [5000, 200, 1500, 900, 3000, 700],
    },
    index=["A", "B", "C", "D", "E", "F"],
)


def test_3つの指標を同じ人数ずつの段階に分ける() -> None:
    scores = rfm_scores(TABLE, levels=3)
    assert scores["R"].to_dict() == {"A": 3, "B": 1, "C": 2, "D": 2, "E": 3, "F": 1}
    assert scores["F"].to_dict() == {"A": 3, "B": 1, "C": 2, "D": 1, "E": 3, "F": 2}
    assert scores["M"].to_dict() == {"A": 3, "B": 1, "C": 2, "D": 2, "E": 3, "F": 1}


def test_最新購買日は近いほど点が高い() -> None:
    scores = rfm_scores(TABLE, levels=2)
    assert scores.loc["A", "R"] == 2
    assert scores.loc["B", "R"] == 1


def test_同じ値は表の並びの順に段階を分ける() -> None:
    tied = pd.DataFrame(
        {"recency": [3, 3], "frequency": [1, 1], "monetary": [100, 100]},
        index=["P", "Q"],
    )
    scores = rfm_scores(tied, levels=2)
    assert scores["F"].to_dict() == {"P": 1, "Q": 2}


@pytest.mark.parametrize("levels", [1, 7])
def test_段階の数は2以上で会員の数以下(levels: int) -> None:
    with pytest.raises(ValueError, match="段階"):
        rfm_scores(TABLE, levels)
```

- 6 人の会員を 3 段階に分けるので、どの点も 2 人ずつです。R は日数が小さいほど、F と M は値が大きいほど、高い点にします
- 段階の数が 1 では分けたことにならず、会員の数より多いと、空の段階ができるので、エラーにします

<!-- replay: run -->
```text
ImportError: cannot import name 'rfm_scores'
```

<!-- replay: add practice/chapter12/rfm.py -->
```python
def rfm_scores(table: pd.DataFrame, levels: int) -> pd.DataFrame:
    """R・F・M を、同じ人数ずつ levels 段階に分けた点。よいほど点が高い。"""
    if not 2 <= levels <= len(table):
        raise ValueError("段階の数は 2 以上、会員の数以下にする")
    labels = list(range(1, levels + 1))

    def score(values: pd.Series, ascending: bool) -> pd.Series:
        order = values.rank(method="first", ascending=ascending)
        return pd.qcut(order, levels, labels=labels).astype(int)

    return pd.DataFrame(
        {
            "R": score(table["recency"], ascending=False),
            "F": score(table["frequency"], ascending=True),
            "M": score(table["monetary"], ascending=True),
        }
    )
```

- 関数の中で定義した関数 `score` は、外側の `levels` と `labels` を使えます。3 つの指標で同じ手順を繰り返さないためのものです
- R は日数が小さいほどよいので、`ascending=False`（大きいほうからの順位）にします。日数が最も大きい会員が順位 1、つまり最も低い点になります
- `qcut` の結果は段階の種類（category）なので、`astype(int)` で整数にします

<!-- replay: run -->
```text
20 passed
```

### 図

`lib/chapter12/plot.py` の `plot_rules(min_support_percent)` は、店舗の明細の、一度でも一緒に買われた組をすべて点にします。全組を取り出すのに、最小支持度を「レシート 1 枚ぶん」（1 ÷ 288）にして `association_rules` を呼んでいます。

- `ax.scatter(横, 縦, color=色)` で点を打ちます。最小支持度より左の組は灰色、右の組は、リフト値が 1 より大きければ青、そうでなければ橙にします
- 最小支持度の縦の破線と、リフト値 1 の横の点線を引きます
- 題名には、残った組の数と、そのうちリフト値が 1 より大きい組の数を書きます

図のテスト（`test/chapter12/test_plot.py`）は、点の数（全部で 90）、残る組とリフト値 1 を超える組の数、点の位置の単位（支持度が %）、2 本の線、題名を確かめます。

### Refactor

`association_rules` は、組ごとの計算を `basket_metrics` に任せ、組を作ることと絞ることだけを書いています。RFM の点は、3 つの指標を同じ関数 `score` で付け、違いは順位の向きだけです。完成形は `lib/chapter12/` で、完成形のテストには、自分で書いたものに、店舗の明細のバスケット分析と RFM 分析のテストと、境界の値（最小支持度 1、明細の最後の日を基準日にする）のテストと、図のテストを足しています。

```bash
uv run pytest test/chapter12
```

```text
32 passed
```

店舗の明細では、bread と milk のリフト値が 1.49、coffee と donut が 3.02 です。RFM の 3 段階で R・F・M がすべて 3 点の会員は、M003、M006、M009、M011、M020 の 5 人です。

### 予想の答え合わせ

次の内容を `practice/chapter12/answer.py` に保存して、`uv run python -m practice.chapter12.answer` で実行します。

```python
import pandas as pd

from lib.chapter12.basket import basket_metrics

baskets = pd.DataFrame(
    {
        "bread": [True] * 40 + [False] * 60,
        "milk": [True] * 30 + [False] * 10 + [True] * 20 + [False] * 40,
    }
)
for x, y in [("bread", "milk"), ("milk", "bread")]:
    m = basket_metrics(baskets, x, y)
    print(
        f"{x} → {y}: 支持度 {m['support']:.2f}、信頼度 {m['confidence']:.2f}、"
        f"リフト値 {m['lift']:.2f}"
    )
```

```text
bread → milk: 支持度 0.30、信頼度 0.75、リフト値 1.50
milk → bread: 支持度 0.30、信頼度 0.60、リフト値 1.50
```

- 1 つ目の問い: 支持度は 30 ÷ 100 = **0.3**、信頼度は 30 ÷ 40 = **0.75**、リフト値は 0.75 ÷ 0.5 = **1.5** です
- 2 つ目の問い: 信頼度は 30 ÷ 50 = 0.6 に **変わり**、リフト値は 0.6 ÷ 0.4 = 1.5 で **変わりません**
- 3 つ目の問い: **組 Q** です。支持度 1% の組 P は、100 枚に 1 枚しか現れず、たまたま数回一緒に買われただけでもリフト値が大きく出ます。隣に並べても、効果が出るかごの数も少なくなります

### ノートブックで試す

`notebooks/ch12_basket_and_rfm_analysis.ipynb` を開き（起動は `uv run jupyter lab --notebook-dir notebooks`）、Run All Cells で実行します。最小支持度をスライダーで動かします。初期値（5%）では 22 組が残り、リフト値が 1 を超えるのは 6 組です。10% に上げると、coffee と donut、bread と milk の 4 組だけが残ります。1% に下げると、cookie と donut（一緒に買われたのは 6 枚）のように、数回しか現れない組のリフト値も 1 を超えて見えます。

## 12.5 規則で言うと

1. **一緒に買われやすさは、偶然と比べて測る。** リフト値は、ふだんの割合の何倍かで、1 が基準になる
2. **めったに現れない組の比は、当てにならない。** 最小支持度で、先に外す
3. **客は、最近・回数・金額の 3 つの向きで見る。** どれか 1 つでは、離れかけた優良客を見落とす

| 混同しやすい点 | 違い（コードで言うと） |
| :--- | :--- |
| 支持度と信頼度 | 支持度は全レシートが分母、信頼度は X を買ったレシートが分母です。`basket_metrics(b, x, y)` と `basket_metrics(b, y, x)` で、信頼度だけが変わります |
| 信頼度とリフト値 | 信頼度が高くても、Y がもともとよく売れる品目なら、リフト値は 1 に近くなります。牛乳は 48% のレシートに載るので、何を買った客でも、牛乳への信頼度は高めに出ます |
| R の日数と R の点 | `rfm_table` の `recency` は小さいほどよく、`rfm_scores` の `R` は大きいほどよい値です |
| 管理図の R と RFM の R | 第 10 章の R は範囲（Range）、この章の R は最新購買日（Recency）です |
| 仮名加工情報と匿名加工情報 | 仮名加工情報は、ほかの情報と照らし合わせれば個人を識別できる余地を残し、主に事業者の中で使います。匿名加工情報は、元に戻せないように加工します |

**このモデルが成り立たない場面**: バスケット分析は、同じレシートに載ったかどうかだけを見ます。リフト値が高くても、一方が他方を買わせたとは限りません（給料日やイベントのように、両方を買わせる別の理由があるかもしれません）。また、会員でない客の明細も含めて数えています。RFM 分析は、会員 ID のある客しか扱えず、期間の区切り方や基準日で点が変わります。同じ値の客を表の並びで別の段階に分けるので、境目の客の点は、並びを変えると入れ替わることがあります。

## 12.6 練習問題

| 種類 | 問題 |
| :--- | :--- |
| 想起 | 本文を閉じて、支持度・信頼度・リフト値の式と、R・F・M のそれぞれの意味を、紙に書いてください |
| 生成 | RFM の点の表から、3 つの点がすべて最高点（`levels`）の会員の ID のリストを返す関数 `best_members(scores, levels)` を、テストから書いてください |
| 多様 | 店舗の明細で、「coffee を買った客は donut も買う」の信頼度を、手で計算してから確かめてください。coffee が載ったレシートは 63 枚、そのうち donut も載ったのは 41 枚です |
| 交互 | 第 11 章の復習です。品目 a・b・c の売上が 600・300・100 円のとき、b の累積構成比はいくつですか |

??? note "解答（先に自分で取り組んでから、開いてください）"

    **想起**: 12.1 の「式とコードの対応」と、12.3 の表と見比べます。

    **生成**: 3 つの列がすべて `levels` と等しい行を選びます。`(scores == levels)` は表の要素ごとの比較で、`.all(axis=1)` は行ごとに「すべて `True` か」です。

    ```python
    def best_members(scores: pd.DataFrame, levels: int) -> list[str]:
        return scores.index[(scores == levels).all(axis=1)].tolist()


    def test_3つの点がすべて最高点の会員を返す() -> None:
        scores = rfm_scores(rfm_table(load_pos(), today="2025-12-01"), levels=3)
        assert best_members(scores, 3) == ["M003", "M006", "M009", "M011", "M020"]
    ```

    **多様**: 41 ÷ 63 = 0.651 です。

    ```python
    def test_多様の解答() -> None:
        metrics = basket_metrics(basket_table(load_pos()), "coffee", "donut")
        assert metrics["confidence"] == pytest.approx(0.651, abs=1e-3)
    ```

    **交互**: (600 + 300) ÷ 1,000 = 0.9 です。

    ```python
    def test_交互の解答() -> None:
        table = pareto_table(pd.Series({"a": 600, "b": 300, "c": 100}))
        assert table.loc["b", "cumulative"] == pytest.approx(0.9)
    ```

## 12.7 振り返り

- 予想は当たりましたか。2 つ目の問いで、信頼度とリフト値のどちらに向きがあるかを、式の分母で確かめてください
- 店舗の明細で、牛乳への信頼度が高いのに、リフト値が 1 を下回る組を探してください。なぜそうなるかを、牛乳のふだんの割合から説明してください

## 12.8 まとめ

- `crosstab` でレシートと品目の表を作り、支持度・信頼度・リフト値で、一緒に買われる品目の組を調べた
- 最小支持度で、めったに現れない組を外した
- `groupby(...).agg` で会員ごとの R・F・M を求め、`rank` と `qcut` で同じ人数ずつの段階の点を付けた

第 13 章では、部門別の売上・粗利益・在庫高から、商品予算計画の指標を計算し、ここまでの章を復習します。
