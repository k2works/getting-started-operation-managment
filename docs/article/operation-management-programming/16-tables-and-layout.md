---
type: Article
title: "第 16 章: 表の集計と工場のレイアウト"
description: "pivot_table で部門の間の運搬量をフロムツーチャートに集計し、P-Q 分析と DI 分析で工場のレイアウトを考える。VE の価値（機能 ÷ コスト）と機能評価値を計算し、改善の対象を選ぶ。"
tags: [article,operation-management-programming,python]
status: draft
generated: { by: claude-code, at: 2026-12-03T00:00:00Z }
---

# 第 16 章: 表の集計と工場のレイアウト

## 16.1 この章の地図

第 14・15 章では、仕事の順序と日程を決めました。この章では、工場の中の **配置** と、製品の **設計** を扱います。部門の間を物がどれだけ動くかを、**`pivot_table`** で縦横の表（**フロムツーチャート**）に集計し、運搬量と距離の積（**DI 分析**）で、近づけるべき部門の組を探します。後半では、製品の機能とコストの比である **価値** を計算し、**VE**（価値工学）で改善する機能を選びます。

![DI 分析の散布図と、機能ごとの価値の棒グラフ](images/ch16-di-and-value.png)

左の図は、例の工場の部門の組ごとに、距離（横）と運搬量（縦）を点で描いた DI 分析の図です。右上の点ほど、運搬の手間が大きい組です。切断 → 溶接（C-W）が最も右上にあり、2 つの部門を近づける候補になります。右の図は、製品の機能ごとの価値（機能評価値 ÷ コスト）です。1 を下回る赤い棒は、機能に比べてコストがかかりすぎている機能です。

| 項目 | 内容 |
| :--- | :--- |
| 運営管理の題材 | 工場のレイアウトの 4 分類、SLP の手順、P-Q 分析、物の流れ分析（フロムツーチャート）、相互関係ダイアグラム、DI 分析、工程分析と工程図記号。製品開発の流れ、VE の価値と 4 つの型、VE の手順と機能評価値 |
| 新しく使う Python | pandas の `pivot_table`、`reindex` |
| あわせて出てくる | `groupby` に列の名前のリストを渡す集計、`numpy.tril`、`collections.abc.Mapping` |
| ファイル | 実装: `lib/chapter16/layout.py`、`lib/chapter16/ve.py`、`lib/chapter16/plot.py`（図）／テスト: `test/chapter16/`（自分で書くときは `practice/chapter16/`） |
| 前提 | [第 11 章](11-pandas-and-abc-analysis.md) のパレート図の表（`pareto_table`）と `groupby`、[第 15 章](15-sorting-and-scheduling.md) の工程の考え方 |

### 式とコードの対応

| 運営管理の式・手順 | コードの名前 |
| :--- | :--- |
| P-Q 分析: 生産量の多い順の累積構成比で、製品別・グループ別・機能別のレイアウトに分ける | `pq_classify` |
| フロムツーチャート: 行が運搬の元、列が運搬の先の部門で、値が運搬量 | `from_to_chart` |
| 工程の順に逆らう運搬量 = 対角線より下の合計 | `reverse_flow` |
| DI 分析: 運搬量（I）× 距離（D） | `di_analysis` |
| 価値 V = 機能 F ÷ コスト C | `value_index` |
| 価値を上げる 4 つの型 | `improvement_pattern` |
| 機能評価値 = 目標コスト × 機能の重要度の比 | `function_evaluation` |
| コスト低減の期待額 = C − F。大きい順に VE の対象にする | `ve_targets` |

## 16.2 予想する

紙で答えてから、先へ進みます。

1. 製品 A〜D の生産量が 600、250、100、50 のとき、累積構成比の境界を 0.8 と 0.95 にして P-Q 分析をすると、それぞれどのレイアウトに向きますか
2. 機能 100、コスト 100 の製品を、機能 150、コスト 110 に変えました。価値を上げる 4 つの型のどれにあたりますか
3. 運搬量 60・距離 30 の部門の組と、運搬量 70・距離 10 の組では、DI 分析でどちらを先に近づけますか

## 16.3 工場の配置と製品の設計

### レイアウトの 4 つの型

| 型 | 並べ方 | 向く生産 |
| :--- | :--- | :--- |
| **製品固定式** | 製品を動かさず、人と設備が製品の所へ行く | 船、大型の機械など、動かせない製品 |
| **機能別**（工程別） | 同じ機能の機械を集める（切断の部門、溶接の部門…） | 多品種少量。経路が製品ごとに違う |
| **製品別**（ライン） | 1 つの製品の工程の順に機械を並べる | 少品種多量。第 5 章のライン |
| **グループ別** | 似た工程の製品をまとめ、その組ごとに機械を並べる（グループテクノロジー） | 中品種中量 |

### SLP と P-Q 分析

**SLP**（システマティック・レイアウト・プランニング）は、レイアウトを決める手順です。おおまかに次の順に進めます。

1. **P-Q 分析**: 製品（P）ごとの生産量（Q）を、多い順に並べる
2. **物の流れ分析**: 部門の間を、何がどれだけ動くかを調べる
3. **アクティビティ相互関係分析**: 物の流れ以外の、部門どうしの近さの必要性（同じ人が見る、騒音を避けるなど）を、記号で評価する
4. **相互関係ダイアグラム**: 2 と 3 をもとに、近くに置く部門を線で結んだ図を描く
5. **面積の決定と配置案の評価**: 必要な面積と使える面積を合わせ、制約を入れたいくつかの案を比べて選ぶ

P-Q 分析は、第 11 章のパレート図と同じ形の表です。生産量の多い少数の製品は製品別レイアウトに、少ない多数の製品は機能別レイアウトに、中ほどはグループ別レイアウトに向きます。

### 物の流れを調べる

製品が工程を進む順を記号で描く **工程分析** は、物の流れ分析の材料になります。工程を、加工（○）、運搬、停滞（貯蔵は ▽）、検査（数量の検査は □、品質の検査は ◇）に分けて記号で並べます（記号の細部は JIS Z 8206 で確かめてください）。加工と検査だけを並べて概略をつかむのが **単純工程分析**、運搬と停滞まで含めてすべて並べるのが **製品工程分析** です。工場の配置図の上に経路を線で描いたものを **流れ線図**、物ではなく作業者の動きを並べたものを **作業者工程分析** と呼びます。部門が多く、製品の経路がいろいろあるときは、部門の間の運搬量を縦横の表にまとめます。これが **フロムツーチャート** です。工程の順に部門を並べると、対角線より上は順方向、下は工程を逆戻りする運搬（逆流）です。**DI 分析** は、部門の組ごとに、距離（Distance）を横、運搬量（Intensity）を縦にとって点を打ちます。右上の点（よく運び、しかも遠い）の組を近づけると、運搬の手間（D × I の合計）が減ります。

### 製品開発と設計

製品は、企画 → **機能設計**（どんな働きをさせるか）→ **生産設計**（どう作れば安く確実に作れるか）→ 試作 → 生産の順に開発します。設計の節目で、関係する部門が集まって設計を確かめる会議を **デザインレビュー** と呼びます。設計・生産技術・購買などの仕事を、順番ではなく同時に進めて開発の期間を縮めるのが **コンカレントエンジニアリング**、問題を開発の早い段階で見つけて手を打つのが **フロントローディング** です。

### VE

**VE**（価値工学）は、製品やサービスの **価値** を上げる活動です。価値は、機能（F）をコスト（C）で割って表します。

$$価値 V = \frac{機能 F}{コスト C}$$

価値を上げる型は、次の 4 つです。必要な機能を下げてコストを下げることは、VE ではありません。

| 型 | 機能 | コスト |
| :--- | :--- | :--- |
| 機能を保ちコストを下げる | → | ↓ |
| 機能を上げコストを保つ | ↑ | → |
| 機能を上げコストを下げる | ↑ | ↓ |
| コストを少し上げ機能を大きく上げる | ↑↑ | ↑ |

VE では、製品を部品ではなく **機能** で見ます。機能は「光を出す」「角度を変える」のように **名詞 + 動詞** で定義します。機能には、製品の働きである **使用機能** と、見た目やデザインのような魅力である **貴重機能** があります。

VE の手順は、大きく、機能の定義 → 機能の評価 → 代替案の作成の 3 つに分かれます。機能の評価では、機能ごとに、その機能に払ってよいコスト（**機能評価値**）を決めます。この章では、製品の目標コストを機能の重要度の比で分けて、機能評価値にします。いまのコストから機能評価値を引いた **コスト低減の期待額** が大きい機能から、代替案を考えます（対象分野の選定）。コストは、作るときだけでなく、使う間と捨てるときまでの合計（**ライフサイクルコスト**）で考えます。

## 16.4 プログラミング

### pivot_table

```text
>>> import pandas as pd
>>> rows = [("cut", "weld", 40), ("cut", "weld", 20), ("drill", "cut", 20)]
>>> moves = pd.DataFrame(rows, columns=["from", "to", "quantity"])
>>> moves.pivot_table(index="from", columns="to", values="quantity",
...                   aggfunc="sum", fill_value=0)
to     cut  weld
from
cut      0    60
drill   20     0
```

- `pivot_table` は、縦長の表を、行（`index`）と列（`columns`）の 2 つの見出しで縦横に集計します。`values` の列を `aggfunc` で集計し、`"sum"` は合計です。cut → weld の 40 と 20 は、1 つのマスの 60 になります
- 組が 1 回も出ないマスは、`fill_value=0` で 0 にします。指定しないと欠損値（NaN）になります
- `表.reindex(index=並び, columns=並び, fill_value=0)` は、行と列を決めた並びにし、表にない行と列を 0 で足します

### Red と Green: P-Q 分析

`practice/chapter16/` を作り、`practice/chapter16/test_layout.py` にテストを書きます。

<!-- replay: imports practice/chapter16/test_layout.py -->
```python
import pandas as pd
import pytest

from practice.chapter16.layout import pq_classify

VOLUMES = pd.Series(
    {"P1": 500, "P2": 300, "P3": 80, "P4": 50, "P5": 30, "P6": 20, "P7": 12, "P8": 8}
)
ORDER = ["cut", "drill", "weld"]
MOVES = pd.DataFrame(
    [
        ("cut", "weld", 40),
        ("cut", "drill", 30),
        ("drill", "weld", 30),
        ("drill", "cut", 20),
        ("cut", "weld", 20),
    ],
    columns=["from", "to", "quantity"],
)
POSITIONS = {"cut": 0, "drill": 10, "weld": 30}
```

- `MOVES` は、部門の間の運搬を 1 行ずつ並べた表です（cut → weld が 2 行あるのは、2 つの製品が通るから）。`POSITIONS` は、直線の上の部門の位置です

<!-- replay: add practice/chapter16/test_layout.py -->
```python
def test_PQ分析は生産量の多い品種から製品別_グループ別_機能別に分ける() -> None:
    table = pq_classify(VOLUMES, product_limit=0.8, group_limit=0.95)
    expected = ["製品別"] * 2 + ["グループ別"] * 2 + ["機能別"] * 4
    assert table["layout"].tolist() == expected
    assert list(table.index) == list(VOLUMES.index)


def test_累積構成比が境界と同じ品種は境界の内側に入れる() -> None:
    table = pq_classify(VOLUMES, product_limit=0.5, group_limit=0.88)
    assert table.loc[["P1", "P3"], "layout"].tolist() == ["製品別", "グループ別"]


@pytest.mark.parametrize(("product", "group"), [(0.9, 0.8), (0, 0.5), (0.5, 1)])
def test_境界は0より大きく1より小さい順に置く(product: float, group: float) -> None:
    with pytest.raises(ValueError, match="境界"):
        pq_classify(VOLUMES, product, group)


@pytest.mark.parametrize(
    "volumes", [pd.Series(dtype=int), pd.Series({"P1": 5, "P2": -1})]
)
def test_生産量は0以上で合計が正(volumes: pd.Series) -> None:
    with pytest.raises(ValueError, match="生産量"):
        pq_classify(volumes, 0.8, 0.95)
```

<!-- replay: run -->
```text
ModuleNotFoundError: No module named 'practice.chapter16.layout'
```

<!-- replay: set practice/chapter16/layout.py -->
```python
"""工場のレイアウトの分析。P-Q 分析、フロムツーチャート、DI 分析。"""

import numpy as np
import pandas as pd

from lib.chapter11.pos import pareto_table


def pq_classify(
    volumes: pd.Series, product_limit: float, group_limit: float
) -> pd.DataFrame:
    """P-Q 分析。生産量の多い順の累積構成比で、向くレイアウトを分ける。

    累積構成比が product_limit 以下を製品別、group_limit 以下をグループ別、
    残りを機能別にする。
    """
    if not 0 < product_limit < group_limit < 1:
        raise ValueError("境界は 0 < 製品別の境界 < グループ別の境界 < 1 にする")
    if volumes.empty or (volumes < 0).any() or volumes.sum() <= 0:
        raise ValueError("生産量は 0 以上で、合計が正でなければならない")
    table = pareto_table(volumes).rename(columns={"sales": "quantity"})
    cumulative = table["cumulative"]
    table["layout"] = np.where(
        cumulative <= product_limit,
        "製品別",
        np.where(cumulative <= group_limit, "グループ別", "機能別"),
    )
    return table
```

- 累積構成比は、第 11 章の `pareto_table` で求め、列の名前 `sales` を `quantity` に変えます。分け方は、ABC 分析と同じく `np.where` を 2 段に重ねます
- `pareto_table` の確かめは「売上」と書いたエラーになるので、先に「生産量」として確かめます

<!-- replay: run -->
```text
7 passed
```

### フロムツーチャート

<!-- replay: imports practice/chapter16/test_layout.py -->
```python
import pandas as pd
import pytest

from practice.chapter16.layout import from_to_chart, pq_classify, reverse_flow
```

<!-- replay: add practice/chapter16/test_layout.py -->
```python
def test_フロムツーチャートは部門の間の運搬量を集計する() -> None:
    chart = from_to_chart(MOVES, ORDER)
    assert chart.to_dict("index") == {
        "cut": {"cut": 0, "drill": 30, "weld": 60},
        "drill": {"cut": 20, "drill": 0, "weld": 30},
        "weld": {"cut": 0, "drill": 0, "weld": 0},
    }


def test_フロムツーチャートの行と列は工程の順() -> None:
    chart = from_to_chart(MOVES, ["weld", "cut", "drill"])
    assert list(chart.index) == list(chart.columns) == ["weld", "cut", "drill"]


def test_対角線より下は工程の順に逆らう運搬() -> None:
    assert reverse_flow(from_to_chart(MOVES, ORDER)) == 20
    assert reverse_flow(from_to_chart(MOVES, ["drill", "cut", "weld"])) == 30


@pytest.mark.parametrize(
    "moves",
    [
        pd.DataFrame([("cut", "paint", 10)], columns=["from", "to", "quantity"]),
        pd.DataFrame([("cut", "weld", -1)], columns=["from", "to", "quantity"]),
    ],
)
def test_順序にない部門と負の運搬量は集計しない(moves: pd.DataFrame) -> None:
    with pytest.raises(ValueError, match="運搬"):
        from_to_chart(moves, ORDER)
```

- `to_dict("index")` は、表を「行 → {列 → 値}」の辞書にします。順序を drill → cut → weld に変えると、cut → drill の 30 が逆流になります

<!-- replay: run -->
```text
ImportError: cannot import name 'from_to_chart'
```

<!-- replay: add practice/chapter16/layout.py -->
```python
def _check_moves(moves: pd.DataFrame, departments: list[str]) -> None:
    named = set(moves["from"]) | set(moves["to"])
    if not named <= set(departments) or (moves["quantity"] < 0).any():
        raise ValueError("運搬は、決めた部門の間で、運搬量が 0 以上でなければならない")


def from_to_chart(moves: pd.DataFrame, order: list[str]) -> pd.DataFrame:
    """フロムツーチャート。行が運搬の元、列が運搬の先の部門で、値が運搬量の合計。

    行と列は order（工程の順）に並べる。
    """
    _check_moves(moves, order)
    chart = moves.pivot_table(
        index="from", columns="to", values="quantity", aggfunc="sum", fill_value=0
    )
    return chart.reindex(index=order, columns=order, fill_value=0)


def reverse_flow(chart: pd.DataFrame) -> int:
    """工程の順に逆らう運搬量の合計。フロムツーチャートの対角線より下の合計。"""
    return int(np.tril(chart.to_numpy(), k=-1).sum())
```

- `set(…) <= set(…)` は、左の集合が右の集合に含まれるかを調べます。運搬の元と先が、すべて決めた部門の中にあるかを確かめます
- `pivot_table` は、表に現れた部門だけを行と列にするので、`reindex` で工程の順に並べ、現れなかった部門（weld の行）を 0 で足します。`np.tril(配列, k=-1)` は、2 次元の配列の対角線より下だけを残します

<!-- replay: run -->
```text
12 passed
```

### DI 分析

<!-- replay: imports practice/chapter16/test_layout.py -->
```python
import pandas as pd
import pytest

from practice.chapter16.layout import (
    di_analysis,
    from_to_chart,
    pq_classify,
    reverse_flow,
)
```

<!-- replay: add practice/chapter16/test_layout.py -->
```python
def test_DI分析は運搬量と距離の積の大きい順に並べる() -> None:
    table = di_analysis(MOVES, POSITIONS)
    assert list(table.index) == [
        ("cut", "weld"),
        ("drill", "weld"),
        ("cut", "drill"),
        ("drill", "cut"),
    ]
    assert table.iloc[0].tolist() == [60, 30, 1800]


def test_DI分析の距離は位置の差の大きさ() -> None:
    table = di_analysis(MOVES, POSITIONS)
    assert table.loc[("drill", "cut"), "distance"] == 10


def test_位置のない部門があればDI分析をしない() -> None:
    with pytest.raises(ValueError, match="運搬"):
        di_analysis(MOVES, {"cut": 0, "drill": 10})
```

<!-- replay: run -->
```text
ImportError: cannot import name 'di_analysis'
```

<!-- replay: imports practice/chapter16/layout.py -->
```python
"""工場のレイアウトの分析。P-Q 分析、フロムツーチャート、DI 分析。"""

from collections.abc import Mapping

import numpy as np
import pandas as pd

from lib.chapter11.pos import pareto_table
```

<!-- replay: add practice/chapter16/layout.py -->
```python
def di_analysis(moves: pd.DataFrame, positions: Mapping[str, float]) -> pd.DataFrame:
    """DI 分析。部門の組ごとの運搬量（I）、距離（D）、その積を、積の大きい順に。"""
    _check_moves(moves, list(positions))
    table = moves.groupby(["from", "to"])["quantity"].sum().to_frame("intensity")
    table["distance"] = [
        abs(positions[end] - positions[start]) for start, end in table.index
    ]
    table["di"] = table["intensity"] * table["distance"]
    return table.sort_values("di", ascending=False, kind="stable")
```

- `groupby(["from", "to"])` のように列の名前のリストを渡すと、2 つの列の組ごとに集計します。結果の行の名前は、`("cut", "weld")` のようなタプルになります
- `.to_frame("intensity")` は、集計した Series を列 1 本の表にします。距離は、位置の差の大きさ（`abs`）です
- 位置の辞書は読むだけなので、型は `Mapping`（読み取りの辞書）にしています。`dict[str, int]` の位置もそのまま渡せます
- `sort_values` の `kind="stable"` は、積が同じ組を元の順のままにします

<!-- replay: run -->
```text
15 passed
```

### VE の価値と 4 つの型

`practice/chapter16/test_ve.py` を作ります。

<!-- replay: imports practice/chapter16/test_ve.py -->
```python
import pandas as pd
import pytest

from practice.chapter16.ve import improvement_pattern, value_index

WEIGHTS = pd.Series({"light": 40, "support": 30, "adjust": 20, "look": 10})
COSTS = pd.Series({"light": 450, "support": 400, "adjust": 150, "look": 200})
```

- 例の製品は、机に置く照明です。機能は、光を出す（light）、本体を支える（support）、角度を変える（adjust）、見た目をよくする（look）の 4 つです。`WEIGHTS` は機能の重要度、`COSTS` はいまのコストです

<!-- replay: add practice/chapter16/test_ve.py -->
```python
def test_価値は機能をコストで割る() -> None:
    assert value_index(300, 400) == 0.75
    assert value_index(0, 400) == 0


@pytest.mark.parametrize(("evaluation", "cost"), [(300, 0), (-1, 400)])
def test_コストは正_機能評価値は0以上(evaluation: float, cost: float) -> None:
    with pytest.raises(ValueError, match="コスト"):
        value_index(evaluation, cost)


@pytest.mark.parametrize(
    ("after", "pattern"),
    [
        ((100, 80), "機能を保ちコストを下げる"),
        ((120, 100), "機能を上げコストを保つ"),
        ((120, 80), "機能を上げコストを下げる"),
        ((150, 110), "コストを少し上げ機能を大きく上げる"),
        ((110, 120), "価値が上がらない"),
        ((100, 100), "価値が上がらない"),
        ((90, 60), "必要な機能を下げている"),
    ],
)
def test_価値を上げる4つの型(after: tuple[float, float], pattern: str) -> None:
    assert improvement_pattern((100, 100), after) == pattern
```

<!-- replay: run -->
```text
ModuleNotFoundError: No module named 'practice.chapter16.ve'
```

<!-- replay: set practice/chapter16/ve.py -->
```python
"""VE（価値工学）。価値、価値を上げる型、機能評価値、対象の選定。"""


def value_index(evaluation: float, cost: float) -> float:
    """価値 = 機能（機能評価値）÷ コスト。"""
    if cost <= 0 or evaluation < 0:
        raise ValueError("コストは正、機能評価値は 0 以上でなければならない")
    return evaluation / cost


def improvement_pattern(before: tuple[float, float], after: tuple[float, float]) -> str:
    """（機能、コスト）の変化が、価値を上げる 4 つの型のどれにあたるか。"""
    (function_before, cost_before), (function_after, cost_after) = before, after
    if function_after < function_before:
        return "必要な機能を下げている"
    if value_index(function_after, cost_after) <= value_index(
        function_before, cost_before
    ):
        return "価値が上がらない"
    if function_after == function_before:
        return "機能を保ちコストを下げる"
    if cost_after == cost_before:
        return "機能を上げコストを保つ"
    if cost_after < cost_before:
        return "機能を上げコストを下げる"
    return "コストを少し上げ機能を大きく上げる"
```

- 機能を下げていないか → 価値が上がったか → 機能が同じか → コストが同じか → コストが下がったか、の順に見て、残りが 4 つ目の型です。価値は `value_index` で比べます

<!-- replay: run -->
```text
25 passed
```

### 機能評価値と VE の対象

<!-- replay: imports practice/chapter16/test_ve.py -->
```python
import pandas as pd
import pytest

from practice.chapter16.ve import (
    function_evaluation,
    improvement_pattern,
    value_index,
    ve_targets,
)
```

<!-- replay: add practice/chapter16/test_ve.py -->
```python
def test_機能評価値は目標コストを重要度の比で分ける() -> None:
    evaluations = function_evaluation(WEIGHTS, target_cost=1000)
    assert evaluations.to_dict() == {
        "light": 400,
        "support": 300,
        "adjust": 200,
        "look": 100,
    }


@pytest.mark.parametrize(
    ("weights", "target"),
    [
        (WEIGHTS, 0),
        (pd.Series(dtype=float), 1000),
        (pd.Series({"light": 1, "look": -1}), 1000),
        (pd.Series({"light": 0}), 1000),
    ],
)
def test_目標コストは正_重要度は0以上で合計が正(
    weights: pd.Series, target: float
) -> None:
    with pytest.raises(ValueError, match="目標コスト"):
        function_evaluation(weights, target)


def test_VEの対象はコスト低減の期待額の大きい順() -> None:
    table = ve_targets(function_evaluation(WEIGHTS, 1000), COSTS)
    assert list(table.index) == ["support", "look", "light", "adjust"]
    assert table.loc["look", "value"] == 0.5
    assert table["reduction"].tolist() == [100, 100, 50, -50]


@pytest.mark.parametrize(
    "costs",
    [
        COSTS.drop("look"),
        COSTS.replace(200, 0),
    ],
)
def test_機能が揃わないか_コストが正でなければ選ばない(costs: pd.Series) -> None:
    with pytest.raises(ValueError, match="コスト"):
        ve_targets(function_evaluation(WEIGHTS, 1000), costs)
```

- 目標コスト 1000 を重要度 40:30:20:10 で分けると、機能評価値は 400、300、200、100 です。いまのコストとの差は 50、100、−50、100 で、期待額が同じ support と look は元の並びの順にします

<!-- replay: run -->
```text
ImportError: cannot import name 'function_evaluation'
```

<!-- replay: imports practice/chapter16/ve.py -->
```python
"""VE（価値工学）。価値、価値を上げる型、機能評価値、対象の選定。"""

import pandas as pd
```

<!-- replay: add practice/chapter16/ve.py -->
```python
def function_evaluation(weights: pd.Series, target_cost: float) -> pd.Series:
    """機能評価値。製品の目標コストを、機能の重要度の比で分ける。"""
    if target_cost <= 0 or weights.empty or (weights < 0).any() or weights.sum() <= 0:
        raise ValueError("目標コストは正、重要度は 0 以上で合計が正でなければならない")
    return weights / weights.sum() * target_cost


def ve_targets(evaluations: pd.Series, costs: pd.Series) -> pd.DataFrame:
    """機能ごとの価値（F ÷ C）とコスト低減の期待額（C − F）を、期待額の大きい順に。"""
    table = pd.DataFrame({"evaluation": evaluations, "cost": costs})
    if table.isna().any().any() or (table["cost"] <= 0).any():
        raise ValueError("機能評価値とコストの機能が揃い、コストが正でなければならない")
    table["value"] = table["evaluation"] / table["cost"]
    table["reduction"] = table["cost"] - table["evaluation"]
    return table.sort_values("reduction", ascending=False, kind="stable")
```

- 2 つの Series から表を作ると、行の名前（機能）で揃えられます。片方にしかない機能は、もう片方が欠損値になるので、`isna()` で見つけてエラーにします

<!-- replay: run -->
```text
33 passed
```

### 図

`lib/chapter16/plot.py` の `plot_di_and_value(p3_quantity, target_cost)` は、例の工場（定数 `EXAMPLE_ROUTES` と `EXAMPLE_POSITIONS`）の DI 分析の散布図を左に、例の照明（`EXAMPLE_WEIGHTS` と `EXAMPLE_COSTS`）の機能ごとの価値を右に描きます。

- `example_moves(p3_quantity)` は、製品ごとの経路を、`zip(route, route[1:])` で隣り合う 2 つの工程の組に分け、運搬の行にします。製品 P3 の運搬量は引数で差し替えます
- 部門は、受入（receive）、切断（cut）、穴あけ（drill）、塗装（paint）、溶接（weld）、出荷（ship）の順に並んでいて、図では頭文字で示します
- 点の名前は `annotate` に `xytext=(4, 4)` と `textcoords="offset points"` を渡し、点から少し右上にずらして書きます。右の棒は、価値が 1 を下回る機能を赤にします

図のテスト（`test/chapter16/test_plot.py`）は、運搬の行の数、点の数と位置、棒の高さと色、題名の DI の合計と目標コストを確かめます。

### Refactor

P-Q 分析は第 11 章の `pareto_table` に、運搬の表の確かめは `_check_moves` に、価値の計算は `value_index` にまとめています。完成形は `lib/chapter16/` で、完成形のテストには、自分で書いたものに、境界の値のテスト（同じ 2 つの境界、生産量 0、1 より小さいコスト、重要度 0）と、図のテストを足しています。

```bash
uv run pytest test/chapter16
```

```text
42 passed
```

### 予想の答え合わせ

次の内容を `practice/chapter16/answer.py` に保存して、`uv run python -m practice.chapter16.answer` で実行します。

```python
import pandas as pd

from lib.chapter16.layout import pq_classify
from lib.chapter16.ve import improvement_pattern

volumes = pd.Series({"A": 600, "B": 250, "C": 100, "D": 50})
print(pq_classify(volumes, 0.8, 0.95)["layout"].tolist())
print(improvement_pattern((100, 100), (150, 110)))
print(60 * 30, 70 * 10)
```

```text
['製品別', 'グループ別', 'グループ別', '機能別']
コストを少し上げ機能を大きく上げる
1800 700
```

- 1 つ目の問い: 累積構成比は 0.6、0.85、0.95、1.0 です。A は **製品別**、B と C は **グループ別**、D は **機能別** です。C は境界の 0.95 と同じなので、グループ別に入ります
- 2 つ目の問い: 価値は 1 から 150 ÷ 110 ≒ 1.36 に上がり、コストも上がっています。**コストを少し上げ機能を大きく上げる** 型です
- 3 つ目の問い: D × I は 1800 と 700 です。運搬量は少なくても遠い、**運搬量 60・距離 30 の組** を先に近づけます

### ノートブックで試す

`notebooks/ch16_tables_and_layout.ipynb` を開き（起動は `uv run jupyter lab --notebook-dir notebooks`）、Run All Cells で実行します。製品 P3 の運搬量と、照明の目標コストをスライダーで動かします。初期値（20、1000）では、DI の合計は 6550 です。目標コストを 1200 にすると、価値が 1 を下回る機能は support と look の 2 つになります。

## 16.5 規則で言うと

1. **縦長の記録は、`pivot_table` で縦横の表に集計する**
2. **よく運び、しかも遠い部門の組から近づける**（D × I の大きい順）
3. **価値は機能をコストで割ったもの。必要な機能は下げない**

| 混同しやすい点 | 違い（コードで言うと） |
| :--- | :--- |
| `groupby` と `pivot_table` | `groupby(["from", "to"])` は組ごとの縦長の結果（行の名前がタプル）、`pivot_table(index="from", columns="to")` は縦横の表です |
| フロムツーチャートの上と下 | 工程の順に並べたとき、対角線より上が順方向、下が逆流です（`reverse_flow`） |
| 機能別と製品別のレイアウト | 機能別は同じ機能の機械を集め（多品種少量）、製品別は工程の順に並べます（少品種多量）。`pq_classify` では、累積構成比の小さい側が製品別です |
| 機能評価値とコスト | 機能評価値（F）は払ってよいコスト、コスト（C）はいま払っているコストです。C − F が大きいほど、下げる余地があります |
| 使用機能と貴重機能 | 使用機能は製品の働き、貴重機能は見た目などの魅力です |

**このモデルが成り立たない場面**: DI 分析は、部門の間の距離を直線の上の位置の差としていて、通路の曲がりや、運ぶ物の重さ・大きさの違いは考えていません。運ぶ物が違うときは、運搬量を重さや運搬の回数などに換算してから集計します。機能評価値を重要度の比で分ける方法は、重要度の付け方で結果が大きく変わります。

## 16.6 練習問題

| 種類 | 問題 |
| :--- | :--- |
| 想起 | 本文を閉じて、VE の価値の式と、価値を上げる 4 つの型を、紙に書いてください |
| 生成 | 運搬の手間の合計（D × I の合計）を返す関数 `transport_work(moves, positions)` を、テストから書いてください |
| 多様 | 例の工場で、塗装（paint）と溶接（weld）の位置を入れ替える（塗装 40、溶接 30）と、DI の合計は 6550 からいくつに減りますか。予想してから確かめてください |
| 交互 | 第 15 章の復習です。仕事 P（前の機械 3、後の機械 2）と Q（1、4）を、ジョンソン法の順に流すと、総所要時間はいくつですか |

??? note "解答（先に自分で取り組んでから、開いてください）"

    **想起**: 16.3 の「VE」と見比べます。

    **生成**: DI 分析の表の `di` の列を合計します。

    ```python
    def transport_work(moves: pd.DataFrame, positions: dict[str, int]) -> int:
        return int(di_analysis(moves, positions)["di"].sum())


    def test_運搬の手間はDIの合計() -> None:
        moves = pd.DataFrame(
            [("cut", "weld", 60), ("drill", "weld", 30)],
            columns=["from", "to", "quantity"],
        )
        positions = {"cut": 0, "drill": 10, "weld": 30}
        assert transport_work(moves, positions) == 60 * 30 + 30 * 20
    ```

    **多様**: **5350** です。切断 → 溶接、穴あけ → 溶接、塗装 → 出荷の距離が 10 ずつ縮み、溶接 → 出荷だけが 10 延びます。(60 + 30 + 60 − 30) × 10 = 1200 減ります。

    ```python
    def test_多様の解答() -> None:
        positions = EXAMPLE_POSITIONS | {"paint": 40, "weld": 30}
        assert di_analysis(example_moves(20), positions)["di"].sum() == 5350
    ```

    **交互**: 前の組は Q（1 ≦ 4）、後ろの組は P なので、順は Q → P で、総所要時間は 7 です。

    ```python
    def test_交互の解答() -> None:
        jobs = {"P": (3, 2), "Q": (1, 4)}
        assert johnson_order(jobs) == ["Q", "P"]
        assert makespan(["Q", "P"], jobs) == 7
    ```

## 16.7 振り返り

- 予想は当たりましたか。3 つ目の問いで、運搬量の多いほうを先に選びませんでしたか。D と I の両方を掛けて比べる理由を、自分の言葉で説明してください
- `pivot_table` を使うと、縦長の記録から縦横の表が一度で作れました。第 11・12 章の POS の分析で、`pivot_table` を使うとわかりやすくなる表はありますか

## 16.8 まとめ

- `pivot_table` と `reindex` で、部門の間の運搬量をフロムツーチャートにし、逆流の量を求めた
- P-Q 分析でレイアウトの型を選び、DI 分析で近づける部門の組を探した
- VE の価値を計算し、価値を上げる型を判定し、機能評価値からコスト低減の期待額の大きい機能を選んだ

第 17 章では、設備の効率と信頼性を計算し、第 4 部の到達チェックで、第 14〜17 章をまとめて確かめます。
