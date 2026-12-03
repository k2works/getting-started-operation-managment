---
type: Article
title: "第 11 章: pandas と ABC 分析"
description: "架空の店舗の 1 か月分の POS の明細を pandas の表で読み込み、品目別の売上を集計して、パレート図と ABC 分析で売れ筋と死に筋を分け、客数 1,000 人あたりの PI 値で品目を比べる。"
tags: [article,operation-management-programming,python]
status: draft
generated: { by: claude-code, at: 2026-12-03T00:00:00Z }
---

# 第 11 章: pandas と ABC 分析

## 11.1 この章の地図

ここから 3 章は、店舗の話です。この章では、架空の店舗の POS（販売時点の記録）の明細から、品目ごとの売上を集計し、どの品目が売上を支えているかを調べます。行と列のある表を扱うために、**pandas** を使います。

![品目別の売上のパレート図](images/ch11-pareto.png)

図は、店舗の 10 品目の 1 か月の売上を多い順に並べた棒（左の軸、円）と、上から足していった **累積構成比**（右の軸、%）の折れ線です。上位 4 品目（青）で売上の 6 割を超え、累積構成比 70% までの品目を A、90% までを B、残りを C に分けています。この図を **パレート図**、この分け方を **ABC 分析** と呼びます。

| 項目 | 内容 |
| :--- | :--- |
| 運営管理の題材 | POS システム（ハードメリットとソフトメリット）、売れ筋と死に筋、PI 値、ABC 分析とパレート図、ABC 分析と発注方式の対応。品揃え（ラインとアイテム、最寄品・買回品・専門品） |
| 新しく使う Python | pandas（`DataFrame`、`Series`、`read_csv`、`groupby`、`sort_values`、`cumsum`） |
| あわせて出てくる | `np.where`、matplotlib の `bar` と `twinx`（右の軸） |
| ファイル | 実装: `lib/chapter11/pos.py`、`lib/chapter11/plot.py`（図）／データ: `data/store_pos.csv`、`data/store_items.csv`／テスト: `test/chapter11/`（自分で書くときは `practice/chapter11/`） |
| 前提 | [第 9 章](09-numpy-and-demand-forecast.md) の NumPy の配列と共通データの読み込み。[第 10 章](10-scipy-and-quality-control.md) の QC 7 つ道具 |

### 式とコードの対応

| 運営管理の式・手順 | コードの名前 |
| :--- | :--- |
| 品目別の売上 = 明細の金額を品目ごとに合計し、多い順に並べる | `item_sales` |
| 構成比 = 品目の売上 ÷ 売上の合計。累積構成比 = 上から足した構成比 | `pareto_table` |
| ABC 分析: 累積構成比が境界以下なら A、次の境界以下なら B、残りは C | `abc_classify` |
| PI 値 = 品目の販売数量（または金額）÷ 客数 × 1,000 | `pi_value` |

### この章から使う共通データ

`data/` の 3 つの表は、架空の店舗の 2025 年 11 月の記録です。`store_items.csv` は 10 品目（5 部門に 2 品目ずつ）の売価と原価、`store_pos.csv` は 288 枚のレシートの明細（641 行）、`store_departments.csv` は部門別の売上・粗利益・在庫高です（第 13 章で使います）。会員 ID は架空の連番で、空の行は会員でない客です。

## 11.2 予想する

紙で答えてから、先へ進みます。

1. 5 品目の売上が、多い順に 500、300、100、60、40 円でした。累積構成比 70% 以下を A、90% 以下を B、残りを C にすると、A・B・C は、それぞれ何品目ですか
2. 客数 250 人の日に、ある品目が 40 個売れました。数量の PI 値はいくつですか
3. 客数がこの店の 2 倍の店と、品目の売れ方を比べます。販売数量と PI 値の、どちらで比べるべきですか

## 11.3 POS データと ABC 分析の考え方

### POS システム

**POS**（Point of Sales、販売時点情報管理）システムは、レジで商品のバーコード（第 3 章の JAN コード）を読み取り、何が、いつ、いくつ、いくらで売れたかを、1 品目ずつ記録する仕組みです。効果は 2 つに分けて考えます。

| 効果 | 中身 |
| :--- | :--- |
| **ハードメリット** | 導入するだけで得られる効果。レジの処理が速く正確になる、値札を 1 つずつ付けなくてよい、レジの担当者の教育が楽になる |
| **ソフトメリット** | 記録を分析して使うことで得られる効果。売れ筋と死に筋をつかむ、品揃えや発注、売場の配置を直す |

POS の記録で、よく売れている品目を **売れ筋**、ほとんど売れない品目を **死に筋** と呼びます。死に筋を売場から外し、空いた棚に売れ筋や新しい品目を置くと、同じ売場で売上を伸ばせます。この章のコードは、ソフトメリットを得るための分析です。

### パレート図と ABC 分析

**ABC 分析** は、次の順で品目を 3 つに分けます。

1. 品目を、売上の多い順に並べる
2. 品目ごとの **構成比**（売上の合計に占める割合）を求める
3. 上から構成比を足していき、**累積構成比** を求める
4. 累積構成比が、ある境界（たとえば 70%）以下の品目を A、次の境界（たとえば 90%）以下の品目を B、残りを C にする

多くの場合、少ない品目で売上の大部分を占めます。A は売れ筋として欠品を防ぎ、C は死に筋の候補として、扱いを見直します。境界の値は、決まったものではなく、店や目的によって変えます。この章では、累積構成比が境界と **ちょうど同じ** 品目は、境界の内側に入れます。

売上の棒と累積構成比の折れ線を重ねた図が **パレート図** です。第 10 章の QC 7 つ道具の 1 つで、品質管理では、不良の件数を原因別に並べて、手を打つ順を決めるのに使います。

ABC 分析は、在庫の管理の方法を決めるのにも使います。A は、売上への影響が大きいので、第 7 章の定期発注方式で、需要を見ながら細かく管理します。C は、手間をかけずに済むように、定量発注方式やダブルビン方式（第 8 章）で管理します。

### PI 値

売れ方を、店の大きさや日によって客数の違う店どうしで比べるとき、販売数量そのものでは比べられません。そこで、客数 1,000 人あたりに直した **PI 値**（Purchase Index）を使います。

$$\text{PI 値} = \frac{\text{品目の販売数量}}{\text{客数}} \times 1000$$

販売数量の代わりに金額を使うと、金額の PI 値になります。客数は、レジを通った客の数で、この章ではレシートの枚数で数えます。

### 品揃えの考え方

品揃えを考えるときの言葉も、ここで整理しておきます。似た用途の商品のまとまりを **ライン**、ラインの中の 1 つ 1 つの商品を **アイテム** と呼びます。ラインを絞って、その中のアイテムを深く揃えるのが **限定ライン**、多くのラインを揃えるのが **フルライン** です。これまで扱わなかったラインを足していくことを **ラインロビング** と呼びます。

商品は、客の買い方でも分けられます。日用品のように、近くの店で手間をかけずに買う **最寄品**、衣料品のように、店を回って比べてから買う **買回品**、高級品のように、特定の店やブランドを指名して買う **専門品** です。この店の 10 品目は、すべて最寄品です。

## 11.4 プログラミング

### pandas の表

```text
>>> import pandas as pd
>>> pos = pd.DataFrame(
...     {"receipt": ["R1", "R1", "R2"], "item": ["milk", "bread", "milk"],
...      "amount": [200, 360, 400]}
... )
>>> pos
  receipt   item  amount
0      R1   milk     200
1      R1  bread     360
2      R2   milk     400
>>> pos["amount"]
0    200
1    360
2    400
Name: amount, dtype: int64
>>> pos[pos["amount"] > 300]
  receipt   item  amount
1      R1  bread     360
2      R2   milk     400
>>> pos.groupby("item")["amount"].sum()
item
bread    360
milk     600
Name: amount, dtype: int64
>>> pos["receipt"].nunique()
2
```

- `pd.DataFrame` は、列に名前の付いた表です。辞書の「列の名前 → 値のリスト」から作れます。左端の 0、1、2 は、行の名前（**index**）です
- `pos["amount"]` のように列を 1 つ取り出すと、名前の付いた 1 列の **Series** になります。第 9 章の NumPy の配列に、行の名前が付いたものです
- `pos[条件]` は、条件が `True` の行だけを取り出します
- `groupby("item")` は、品目ごとに行をまとめ、`["amount"].sum()` で、まとまりごとに金額を合計します。結果の Series は、品目が行の名前になります
- `nunique()` は、重複を除いた値の数です。レシートの番号の数を数えると、客数になります

```text
>>> sales = pd.Series({"tea": 200, "milk": 500, "bread": 300})
>>> sales.sort_values(ascending=False)
milk     500
bread    300
tea      200
dtype: int64
>>> sales.sort_values(ascending=False).cumsum()
milk      500
bread     800
tea      1000
dtype: int64
```

`sort_values(ascending=False)` は、値の大きい順に並べ替えます。`cumsum()` は、第 9 章の `np.cumsum` と同じ累計で、行の名前は付いたままです。

### Red と Green: 品目別の売上とパレート図の表

`practice/chapter11/` を作り（`mkdir practice/chapter11`）、`practice/chapter11/test_pos.py` にテストを書きます。手で計算できる、小さな明細と売上を使います。

<!-- replay: imports practice/chapter11/test_pos.py -->
```python
import pandas as pd
import pytest

from practice.chapter11.pos import item_sales, pareto_table

SALES = pd.Series({"tea": 200, "milk": 500, "bread": 300})
POS = pd.DataFrame(
    {
        "receipt": ["R1", "R1", "R2", "R3", "R3"],
        "item": ["milk", "bread", "milk", "tea", "milk"],
        "quantity": [1, 2, 1, 3, 2],
        "amount": [200, 360, 200, 420, 400],
    }
)
```

<!-- replay: add practice/chapter11/test_pos.py -->
```python
def test_品目別の売上は金額を合計して多い順に並べる() -> None:
    sales = item_sales(POS)
    assert sales.to_dict() == {"milk": 800, "tea": 420, "bread": 360}
    assert sales.index.tolist() == ["milk", "tea", "bread"]


def test_パレート図の表は構成比と累積構成比を持つ() -> None:
    table = pareto_table(SALES)
    assert table.index.tolist() == ["milk", "bread", "tea"]
    assert table["share"].tolist() == pytest.approx([0.5, 0.3, 0.2])
    assert table["cumulative"].tolist() == pytest.approx([0.5, 0.8, 1.0])


def test_割り切れない構成比も合計は1になる() -> None:
    table = pareto_table(pd.Series({"a": 1, "b": 1, "c": 1}))
    assert table["share"].tolist() == pytest.approx([1 / 3] * 3)
    assert table["cumulative"].iloc[-1] == pytest.approx(1)


@pytest.mark.parametrize(
    "sales", [pd.Series(dtype=int), pd.Series({"a": 0}), pd.Series({"a": -1})]
)
def test_売上は0以上で合計が正でなければ並べない(sales: pd.Series) -> None:
    with pytest.raises(ValueError, match="売上"):
        pareto_table(sales)
```

- `to_dict()` は Series を辞書に、`index.tolist()` は行の名前をリストにします。辞書は並びを比べないので、並びは `index` で確かめます
- `iloc[-1]` は、位置で数えて最後の値です
- 空の売上、合計が 0 の売上、負の売上は、構成比を計算できないので、エラーにします

<!-- replay: run -->
```text
ModuleNotFoundError: No module named 'practice.chapter11.pos'
```

`practice/chapter11/pos.py` に書きます。

<!-- replay: set practice/chapter11/pos.py -->
```python
"""POS データの分析。品目別の売上、パレート図の表、ABC 分析、PI 値。"""

import pandas as pd


def item_sales(pos: pd.DataFrame) -> pd.Series:
    """品目別の売上（金額の合計）を、多い順に並べる。"""
    return pos.groupby("item")["amount"].sum().sort_values(ascending=False)


def pareto_table(sales: pd.Series) -> pd.DataFrame:
    """売上の多い順に、売上・構成比・累積構成比を並べた表。"""
    if sales.empty or (sales < 0).any() or sales.sum() <= 0:
        raise ValueError("売上は 0 以上で、合計が正でなければならない")
    ordered = sales.sort_values(ascending=False)
    total = ordered.sum()
    return pd.DataFrame(
        {
            "sales": ordered,
            "share": ordered / total,
            "cumulative": ordered.cumsum() / total,
        }
    )
```

- `sales.empty` は、要素が 1 つもないかどうかです
- Series どうしや、Series と数の計算は、NumPy と同じく要素ごとです。行の名前は付いたままなので、`pd.DataFrame` に渡すと、品目を行の名前にした表になります
- 累積構成比は、構成比を足していかずに、売上の累計を合計で割って求めます。小数を何度も足すと誤差がたまり、最後が 1 にならないことがあるからです

<!-- replay: run -->
```text
6 passed
```

### ABC の区分を付ける

<!-- replay: imports practice/chapter11/test_pos.py -->
```python
import pandas as pd
import pytest

from practice.chapter11.pos import abc_classify, item_sales, pareto_table
```

<!-- replay: add practice/chapter11/test_pos.py -->
```python
def test_累積構成比が境界以下の品目をAとBに分ける() -> None:
    # 累積構成比が境界とちょうど同じ品目は、境界の内側に入れる
    table = abc_classify(SALES, a_limit=0.5, b_limit=0.8)
    assert table["rank"].to_dict() == {"milk": "A", "bread": "B", "tea": "C"}


@pytest.mark.parametrize(("a", "b"), [(0, 0.9), (0.7, 0.7), (0.9, 0.7), (0.7, 1)])
def test_境界は0より大きくAはBより小さく1未満(a: float, b: float) -> None:
    with pytest.raises(ValueError, match="境界"):
        abc_classify(SALES, a_limit=a, b_limit=b)
```

<!-- replay: run -->
```text
ImportError: cannot import name 'abc_classify'
```

`practice/chapter11/pos.py` の先頭の `import` を書き換え、関数を足します。

<!-- replay: imports practice/chapter11/pos.py -->
```python
"""POS データの分析。品目別の売上、パレート図の表、ABC 分析、PI 値。"""

import numpy as np
import pandas as pd
```

<!-- replay: add practice/chapter11/pos.py -->
```python
def abc_classify(sales: pd.Series, a_limit: float, b_limit: float) -> pd.DataFrame:
    """累積構成比が a_limit 以下を A、b_limit 以下を B、残りを C にする。"""
    if not 0 < a_limit < b_limit < 1:
        raise ValueError("境界は 0 < A の境界 < B の境界 < 1 にする")
    table = pareto_table(sales)
    cumulative = table["cumulative"]
    table["rank"] = np.where(
        cumulative <= a_limit, "A", np.where(cumulative <= b_limit, "B", "C")
    )
    return table
```

- `np.where(条件, 真のときの値, 偽のときの値)` は、要素ごとに値を選んだ配列を返します。2 つ重ねると、3 つの区分になります
- `table["rank"] = …` は、表に新しい列を足します
- 売上はふつう整数なので、累積構成比は「整数 ÷ 整数」の 1 回の割り算です。`0.5` のような境界とちょうど同じ値は、境界の書き方と同じ小数になり、`<=` で正しく比べられます

<!-- replay: run -->
```text
11 passed
```

### PI 値

<!-- replay: imports practice/chapter11/test_pos.py -->
```python
import pandas as pd
import pytest

from practice.chapter11.pos import abc_classify, item_sales, pareto_table, pi_value
```

<!-- replay: add practice/chapter11/test_pos.py -->
```python
def test_PI値は客数1000人あたりの販売数量() -> None:
    # 客数（レシートの数）は 3。牛乳は 1 + 1 + 2 = 4 個なので、4 ÷ 3 × 1000
    pi = pi_value(POS)
    assert pi["milk"] == pytest.approx(4000 / 3)
    assert pi["tea"] == pytest.approx(1000)


def test_金額のPI値も求められる() -> None:
    pi = pi_value(POS, column="amount")
    assert pi["bread"] == pytest.approx(120_000)


def test_PI値は数量か金額で求める() -> None:
    with pytest.raises(ValueError, match="数量か金額"):
        pi_value(POS, column="receipt")
```

<!-- replay: run -->
```text
ImportError: cannot import name 'pi_value'
```

<!-- replay: add practice/chapter11/pos.py -->
```python
def pi_value(pos: pd.DataFrame, column: str = "quantity") -> pd.Series:
    """PI 値。客数（レシートの数）1,000 人あたりの、品目別の販売数量か金額。"""
    if column not in ("quantity", "amount"):
        raise ValueError("PI 値は、数量か金額（quantity か amount）で求める")
    customers = pos["receipt"].nunique()
    return pos.groupby("item")[column].sum() / customers * 1000
```

<!-- replay: run -->
```text
14 passed
```

### 店舗のデータを読み込む

完成形の `lib/chapter11/pos.py` には、共通データを読み込む 2 つの関数があります。

```python
def load_pos() -> pd.DataFrame:
    """架空の店舗の、2025 年 11 月の POS の明細。1 行が、レシートの 1 品目。"""
    return pd.read_csv(DATA_DIR / "store_pos.csv", dtype={"member": "string"})


def load_items() -> pd.DataFrame:
    """架空の店舗の商品表。品目を行の名前（index）にし、部門・売価・原価を持つ。"""
    return pd.read_csv(DATA_DIR / "store_items.csv", index_col="item")
```

- `pd.read_csv` は、CSV を読み込んで表にします。第 9 章の `csv.DictReader` と違い、数字の列は、そのまま数の列になります
- `dtype={"member": "string"}` は、会員 ID の列を文字列として読む指定です。空の欄は、欠けた値（`<NA>`）になります
- `index_col="item"` は、品目の列を行の名前にします。`items.loc["milk"]` で、牛乳の行を取り出せます

### 図

`lib/chapter11/plot.py` の `plot_pareto(a_percent, b_percent)` は、境界をパーセントで受け取り、`abc_classify` の表から図を描きます。

- `ax.bar(品目, 売上, color=色のリスト)` で、区分ごとに色を変えた棒を立てます
- `ax.twinx()` は、横軸を共有して、右側に別の縦軸を持つグラフを作ります。棒（円）と累積構成比（%）のように、単位の違う 2 つを重ねるときに使います
- 題名には、`value_counts()`（値ごとの個数）で数えた、区分ごとの品目の数を書きます

図のテスト（`test/chapter11/test_plot.py`）は、棒の高さと並び、色の切れ目、累積構成比の最後が 100% であること、境界の線、題名の品目の数を確かめます。

### Refactor

ABC の区分は `pareto_table` の表に列を足すだけにしたので、構成比の計算は 1 か所にしかありません。PI 値の数量と金額の違いは、集計する列の名前だけです。完成形は `lib/chapter11/` で、完成形のテストには、自分で書いたものに、店舗のデータの読み込みと、店舗の 10 品目の ABC 分析のテストと、図のテストを足しています。

```bash
uv run pytest test/chapter11
```

```text
25 passed
```

### 予想の答え合わせ

次の内容を `practice/chapter11/answer.py` に保存して、`uv run python -m practice.chapter11.answer` で実行します。

```python
import pandas as pd

from lib.chapter11.pos import abc_classify

sales = pd.Series({"p": 500, "q": 300, "r": 100, "s": 60, "t": 40})
print(abc_classify(sales, 0.7, 0.9)["rank"].tolist())
print(f"PI 値 {40 / 250 * 1000:.0f}")
```

```text
['A', 'B', 'B', 'C', 'C']
PI 値 160
```

- 1 つ目の問い: 累積構成比は 50%、80%、90%、96%、100% です。A は 1 品目、B は 2 品目（80% と、ちょうど 90% の品目）、C は 2 品目です。1 品目目だけで 70% に届かないので、A は 1 品目しかありません
- 2 つ目の問い: 40 ÷ 250 × 1,000 = **160** です
- 3 つ目の問い: **PI 値** です。客数が 2 倍の店では、同じ売れ方でも販売数量は 2 倍になります。客数 1,000 人あたりに直すと、店の大きさによらずに比べられます

### ノートブックで試す

`notebooks/ch11_pandas_and_abc_analysis.ipynb` を開き（起動は `uv run jupyter lab --notebook-dir notebooks`）、Run All Cells で実行します。A と B の境界をスライダーで動かします。初期値（A 70%、B 90%）では、A・B・C は 4・4・2 品目です。donut の累積構成比は 70.2% なので、A の境界を 75% に上げると、donut が A に入ります。

## 11.5 規則で言うと

1. **売れ方は、多い順に並べ、累積で見る。** 少ない品目が売上の大部分を占める
2. **大きさの違うものは、1,000 人あたりのように、同じ基準に直して比べる**
3. **表の計算は、行ごとの繰り返しを書かずに、列と `groupby` で書く**

| 混同しやすい点 | 違い（コードで言うと） |
| :--- | :--- |
| 構成比と累積構成比 | `share` は品目ごとの割合、`cumulative` は上から足した割合で、最後が 1 になります |
| 数量の PI 値と金額の PI 値 | `pi_value(pos)` は `quantity`、`pi_value(pos, column="amount")` は `amount` を合計します。分母の客数は同じです |
| 客数と明細の行数 | 客数は `pos["receipt"].nunique()`（レシートの枚数）です。`len(pos)` は明細の行数で、1 枚のレシートに何行もあります |
| ハードメリットとソフトメリット | この章のコードで得るのは、記録を分析して使うソフトメリットです |
| DataFrame と Series | 表全体が `DataFrame`、列を 1 つ取り出したものが `Series` です |

**このモデルが成り立たない場面**: ABC 分析は、1 か月の売上だけで品目を並べます。季節の品目や、発売したばかりの品目は、その月の売上だけで死に筋とは言えません。C の品目が、ほかの品目と一緒に買われて客を呼んでいる（第 12 章のバスケット分析）こともあります。また、売上で並べた A と、粗利益で並べた A は、同じとは限りません。PI 値の客数をレシートの枚数で数えると、同じ客が 1 日に 2 回来れば 2 人と数えます。

## 11.6 練習問題

| 種類 | 問題 |
| :--- | :--- |
| 想起 | 本文を閉じて、ABC 分析の 4 つの手順と、PI 値の式を、紙に書いてください |
| 生成 | ABC 分析の表から、C の品目（死に筋の候補）の名前のリストを返す関数 `dead_items(table)` を、テストから書いてください |
| 多様 | 店舗のデータで、milk の金額の PI 値を、手で計算してから確かめてください。milk の 1 か月の売上は 40,000 円、客数は 288 人です |
| 交互 | 第 10 章の復習です。不良率 10% のロットから 10 個を抜き取り、不良が 1 個もなければ合格とします。合格する確率は、小数第 3 位まででいくつですか |

??? note "解答（先に自分で取り組んでから、開いてください）"

    **想起**: 11.1 の「式とコードの対応」と、11.3 の手順と見比べます。

    **生成**: 区分の列が `"C"` の行の名前を取り出します。

    ```python
    def dead_items(table: pd.DataFrame) -> list[str]:
        return table.index[table["rank"] == "C"].tolist()


    def test_C区分の品目を死に筋の候補として返す() -> None:
        sales = pd.Series({"tea": 200, "milk": 500, "bread": 300})
        assert dead_items(abc_classify(sales, 0.5, 0.8)) == ["tea"]
    ```

    **多様**: 40,000 ÷ 288 × 1,000 = 138,888.9… です。

    ```python
    def test_多様の解答() -> None:
        pi = pi_value(load_pos(), column="amount")
        assert pi["milk"] == pytest.approx(138_888.9, abs=0.1)
    ```

    **交互**: 0.9<sup>10</sup> ≒ 0.349 です。

    ```python
    def test_交互の解答() -> None:
        assert acceptance_probability(10, 0, 0.1) == pytest.approx(0.349, abs=1e-3)
    ```

## 11.7 振り返り

- 予想は当たりましたか。1 つ目の問いで、累積構成比がちょうど 90% の品目をどちらに入れたかを確かめてください。境界の扱いは、決めておかないと、人によって結果が変わります
- この章で、for 文を 1 つも書かずに済んだ計算を挙げてください

## 11.8 まとめ

- pandas の `read_csv` で POS の明細を表にし、`groupby` で品目別の売上を集計した
- 構成比と累積構成比の表を作り、ABC 分析で品目を 3 つに分け、パレート図を描いた
- 客数 1,000 人あたりの PI 値で、品目の売れ方を比べた

第 12 章では、同じ明細から、一緒に買われる品目と、客ごとの買い方を分析します。
