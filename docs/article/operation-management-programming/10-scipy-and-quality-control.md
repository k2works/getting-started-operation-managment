---
type: Article
title: "第 10 章: SciPy と品質管理"
description: "架空の工場の部品の測定値から X̄-R 管理図の線を求めて異常な日を見つけ、抜取検査の OC 曲線と生産者危険・消費者危険を二項分布で計算する。SciPy の統計の関数を使う。"
tags: [article,operation-management-programming,python]
status: draft
generated: { by: claude-code, at: 2026-12-03T00:00:00Z }
---

# 第 10 章: SciPy と品質管理

## 10.1 この章の地図

この章では、品質を数で管理します。前半は、工程が「いつもどおり」に動いているかを見張る **管理図**、後半は、ロット（同じ条件で作った製品のまとまり）の一部だけを調べて合否を決める **抜取検査** です。どちらも、ばらつきを確率で扱います。確率の分布の計算には、**SciPy**（`scipy.stats`）を使います。

![工場の検査の X̄-R 管理図](images/ch10-control-chart.png)

図は、架空の工場で、部品の長さ（狙いは 50.00 mm）を 1 日に 5 個ずつ 20 日測った記録の管理図です。上の X̄ 管理図は日ごとの平均、下の R 管理図は日ごとの範囲（最大 − 最小）で、赤い破線が管理限界、緑の線が中心線です。第 17 群（17 日目）の平均だけが上方管理限界を越え、×印が付いています。その日に、工程に何かが起きたと考えて、原因を調べます。

| 項目 | 内容 |
| :--- | :--- |
| 運営管理の題材 | 品質の定義（設計品質と製造品質）、SQC・TQC・TQM、品質特性、品質展開。QC 7 つ道具（管理図、ヒストグラムほか）と新 QC 7 つ道具。全数検査と抜取検査、OC 曲線、生産者危険と消費者危険、仮説検定との対応。HACCP |
| 新しく使う Python | SciPy（`scipy.stats.binom`、`scipy.stats.norm`、`scipy.integrate.quad`）、NumPy の `axis` |
| あわせて出てくる | `collections.abc.Sequence`、`enumerate(…, start=1)`、matplotlib の `hist`・`axvline`、1 つの図に 2 枚のグラフ |
| ファイル | 実装: `lib/chapter10/control_chart.py`、`lib/chapter10/sampling.py`、`lib/chapter10/plot.py`（図）／データ: `data/factory_inspection.csv`／テスト: `test/chapter10/`（自分で書くときは `practice/chapter10/`） |
| 前提 | [第 8 章](08-random-and-safety-stock.md) の正規分布。[第 9 章](09-numpy-and-demand-forecast.md) の NumPy の配列と共通データ |

### 式とコードの対応

| 運営管理の式・手順 | コードの名前 |
| :--- | :--- |
| X̄ 管理図の線: X̄ の平均 ± A2 × R の平均 | `xbar_r_limits` |
| R 管理図の線: D3 × R の平均、D4 × R の平均 | `xbar_r_limits` |
| 群の大きさごとの係数 A2・D3・D4 の表 | `CONTROL_CHART_FACTORS` |
| 管理限界の外に出た点を探す | `out_of_control` |
| ロットが合格する確率 = 不良が c 個以下の確率（二項分布） | `acceptance_probability`、`oc_curve` |
| 生産者危険 α = 1 − 良いロットが合格する確率 | `producer_risk` |
| 消費者危険 β = 悪いロットが合格する確率 | `consumer_risk` |

## 10.2 予想する

紙で答えてから、先へ進みます。

1. 1 日に 5 個ずつ測り、日ごとの平均の平均が 50.00 mm、範囲の平均が 0.20 mm でした。群の大きさ 5 の係数 A2 は 0.577 です。X̄ 管理図の上方管理限界は何 mm ですか
2. 不良率 10% のロットから 10 個を抜き取り、不良が 1 個もなければ合格（合格判定個数 0）とします。このロットが合格する確率は、およそ何 % ですか
3. 抜取数 50 個のまま、合格判定個数を 1 個から 3 個に増やすと、生産者危険と消費者危険は、それぞれ上がりますか、下がりますか

## 10.3 品質管理の考え方

### 品質とは

品質は、製品が、使う人の求めにどれだけ合っているかです。品質には 2 つの段階があります。

| 品質 | 意味 | 別の呼び方 |
| :--- | :--- | :--- |
| **設計品質** | 設計図や仕様で、狙いとして決めた品質 | ねらいの品質 |
| **製造品質** | 実際にできあがった製品が、設計品質にどれだけ合っているか | できばえの品質、適合の品質 |

長さ・重さ・強度など、品質を表す具体的な性質を **品質特性** と呼びます。この章の部品の長さも品質特性です。顧客の求め（要求品質）を、設計の品質特性に順に置き換えていく方法を **品質展開** と呼びます。

統計の方法で品質を管理することを **SQC**（統計的品質管理）と呼びます。それを製造部門だけでなく、設計・購買・営業まで、全社で行うのが **TQC**（総合的品質管理）、さらに経営の目標と結び付けて組織全体の仕組みとして進めるのが **TQM**（総合的品質経営）です。

### QC 7 つ道具と新 QC 7 つ道具

主に数値のデータを整理する道具を、**QC 7 つ道具** と呼びます。

| 道具 | 使い方 | この連載 |
| :--- | :--- | :--- |
| 管理図 | 工程が安定しているかを、時間の順に見張る | この章 |
| ヒストグラム | 値のばらつきの形と、規格との位置を見る | この章 |
| パレート図 | 不良や損失を、原因別に多い順に並べ、重点を決める | 第 11 章 |
| 散布図 | 2 つの量の関係を見る | 第 9 章 |
| 特性要因図 | 結果（特性）と、原因（要因）のつながりを、魚の骨の形に整理する | 説明のみ |
| チェックシート | 記録や点検の漏れを防ぐ、決まった形の用紙 | 説明のみ |
| 層別 | データを、機械・作業者・材料などの区分に分けて比べる | 説明のみ |

言葉のデータ（意見や事実）を整理する道具は、**新 QC 7 つ道具** と呼びます。親和図法、連関図法、系統図法、マトリックス図法、アローダイアグラム法、PDPC 法、マトリックス・データ解析法の 7 つです。アローダイアグラムは、第 14 章の PERT と同じ考え方です。

### 管理図

同じ工程で作っても、製品の寸法は少しずつばらつきます。ばらつきには、材料のわずかな差のように、いつもある **偶然原因** によるものと、刃物の摩耗や設定のずれのように、取り除ける **異常原因** によるものがあります。管理図は、異常原因によるばらつきだけを見つけるための図です。

**X̄-R 管理図** では、1 日に n 個（群の大きさ）ずつ測り、群ごとの平均 X̄ と範囲 R を点として打ちます。線は、次の式で引きます。$\bar{\bar{X}}$ は X̄ の平均、$\bar{R}$ は R の平均です。

$$\text{X̄ 管理図: } \bar{\bar{X}} \pm A_2 \bar{R} \qquad \text{R 管理図: } D_3 \bar{R} \text{（下）}, \ D_4 \bar{R} \text{（上）}$$

係数 A2・D3・D4 は、群の大きさで決まる数で、品質管理の教科書には表として載っています。この表の数は、測定値が正規分布に従うとして、範囲の平均から標準偏差を見積もり、平均から ±3 標準偏差（偶然原因だけなら、点の約 99.7% が入る幅）に線を引くように決めたものです。群の大きさが 6 以下では D3 は 0 で、R 管理図の下の線は引きません。

点が管理限界の外に出たら、異常原因があると考えます。外に出なくても、中心線の片側に点が続く、上がり続けるなどの **くせ** があれば、異常を疑います。この章では、外に出た点だけをコードで探します。

管理限界は、規格（図面の許容差）とは別のものです。管理限界は工程の実力から決まり、規格は製品の使い方から決まります。そこで、規格の上限・下限と値のばらつきの関係は、**ヒストグラム** で見ます。

![工場の検査の測定値のヒストグラム](images/ch10-histogram.png)

100 個の測定値の分布です。赤い破線は規格（50.00 ± 0.50 mm）の上限と下限です。ほとんどは規格の中に収まっていますが、右端の 2 個は上限を越えています。この 2 個は、管理図で異常が見つかった第 17 群のものです。

### 全数検査と抜取検査

検査には、全部を調べる **全数検査** と、ロットから決まった数を抜き取って調べ、その結果でロット全体の合否を決める **抜取検査** があります。

| 検査 | 向く場面 |
| :--- | :--- |
| 全数検査 | 不良品が 1 つでも出ると重大な事故になる。検査が安くて速い |
| 抜取検査 | ロットが大きい。検査で製品を壊す（破壊検査）。ある程度の不良の混入が許される |

抜取検査の方式は、**抜取数** n と **合格判定個数** c の組で決めます。n 個を抜き取って、不良品が c 個以下ならロットを合格にします。

抜き取りは偶然に左右されるので、同じロットでも、合格することも不合格になることもあります。ロットの不良率が p のとき、n 個の中の不良品の数は **二項分布** に従います（ロットが n に比べて十分大きいとします）。合格する確率 L(p) は、不良品が 0 個、1 個、…、c 個になる確率の和です。

$$L(p) = \sum_{k=0}^{c} \binom{n}{k} p^k (1 - p)^{n - k}$$

不良率 p を横軸、合格する確率 L(p) を縦軸にした曲線を **OC 曲線**（検査特性曲線）と呼びます。

![抜取数 50、合格判定個数 1 の OC 曲線](images/ch10-oc-curve.png)

### 生産者危険と消費者危険

| 危険 | 意味 | 記号 |
| :--- | :--- | :--- |
| **生産者危険** | 合格させたい良いロット（不良率が十分に小さい）が、不合格になる確率 | α |
| **消費者危険** | 不合格にしたい悪いロット（不良率が大きい）が、合格になる確率 | β |

OC 曲線で言うと、α は良いロットの位置で「1 − 曲線の高さ」、β は悪いロットの位置での曲線の高さです。この章では、不良率 1% のロットを良いロット、10% のロットを悪いロットとします。図の題名の alpha と beta が、その 2 つです。

抜取数を増やすと、曲線は崖のように急になり、α も β も小さくできます。その代わり、検査の手間が増えます。抜取数を変えずに合格判定個数を増やすと、曲線は右に動き、α は下がって β は上がります。

### 仮説検定との対応

抜取検査は、統計の **仮説検定** と同じ形をしています。「このロットは良いロットである」を **帰無仮説**、「悪いロットである」を **対立仮説** とすると、次のように対応します。

| 抜取検査 | 仮説検定 |
| :--- | :--- |
| 良いロットを不合格にする（生産者危険 α） | 正しい帰無仮説を棄却する誤り（第 1 種の誤り）。その確率が有意水準 |
| 悪いロットを合格にする（消費者危険 β） | 正しくない帰無仮説を棄却しない誤り（第 2 種の誤り） |

### HACCP

**HACCP**（ハサップ）は、食品の衛生管理の方法です。できあがった製品を抜き取って検査するのではなく、原材料の受入から出荷までの工程で、食中毒などの原因になる危害を分析し、特に重要な工程（**重要管理点**、CCP）を決めて、そこを連続して監視・記録します。日本では、食品衛生法の改正で、原則として食品を扱う事業者に、HACCP に沿った衛生管理が求められるようになりました。対象と時期の詳細は、厚生労働省の公開資料で確かめてください。

HACCP は、**7 原則 12 手順** で導入します。手順 1〜5 は準備、手順 6〜12 が 7 原則です。

| 手順 | 内容 |
| :--- | :--- |
| 1〜5 | HACCP チームを作る、製品を説明する、意図する用途と対象の消費者を確かめる、製造工程の一覧図を作る、その図を現場で確かめる |
| 6（原則 1） | 危害要因を分析する |
| 7（原則 2） | 重要管理点（CCP）を決める |
| 8（原則 3） | 管理基準（たとえば加熱の温度と時間）を決める |
| 9（原則 4） | モニタリングの方法を決める |
| 10（原則 5） | 管理基準を外れたときの改善措置を決める |
| 11（原則 6） | 検証の方法を決める |
| 12（原則 7） | 記録と保存の方法を決める |

HACCP の考え方は、管理図と同じく、「できたものを検査する」より「工程を見張って、不良を作らない」ことに重きを置きます。

## 10.4 プログラミング

### NumPy の `axis` と、SciPy の分布

```text
>>> import numpy as np
>>> data = np.array([[10, 12, 11], [9, 11, 13], [11, 11, 14]])
>>> data.mean(axis=1)
array([11., 11., 12.])
>>> np.ptp(data, axis=1)
array([2, 4, 3])
>>> data.mean(axis=0)
array([10.        , 11.33333333, 12.66666667])
>>> from scipy.stats import binom, norm
>>> float(binom.cdf(0, 10, 0.1))
0.34867844009999993
>>> float(binom.pmf(1, 5, 0.1))
0.32805
>>> float(norm.cdf(3) - norm.cdf(-3))
0.9973002039367398
```

- 2 次元の配列（表）の計算では、`axis` で向きを決めます。`axis=1` は行ごと（横に）、`axis=0` は列ごと（縦に）計算します。この章では、行を 1 つの群にするので、`axis=1` で群ごとの平均と範囲を求めます
- `np.ptp` は、範囲（最大 − 最小）を返します。peak to peak の略です
- `binom` は二項分布です。`binom.cdf(c, n, p)` は、n 回のうち当たり（不良）が c 回以下になる確率、`binom.pmf(k, n, p)` は、ちょうど k 回になる確率です
- `norm` は正規分布です。第 8 章の `NormalDist` と同じ計算ができ、SciPy の数値積分などと組み合わせて使えます。平均 ±3 標準偏差に入る確率は約 99.73% です

### Red と Green: 管理図の線

`practice/chapter10/` を作り（`mkdir practice/chapter10`）、`practice/chapter10/test_control_chart.py` にテストを書きます。手で計算できる、群の大きさ 3 の小さな表を使います。

<!-- replay: imports practice/chapter10/test_control_chart.py -->
```python
import pytest

from practice.chapter10.control_chart import xbar_r_limits

SUBGROUPS = [[10, 12, 11], [9, 11, 13], [11, 11, 14]]
```

<!-- replay: add practice/chapter10/test_control_chart.py -->
```python
def test_X管理図の中心線は群の平均の平均() -> None:
    xbar, _ = xbar_r_limits(SUBGROUPS)
    # 群の平均は 11、11、12 なので、中心線は 34 / 3
    assert xbar.center == pytest.approx(34 / 3)


def test_R管理図の中心線は範囲の平均() -> None:
    _, r = xbar_r_limits(SUBGROUPS)
    # 範囲は 2、4、3 なので、中心線は 3
    assert r.center == pytest.approx(3)


def test_X管理図の管理限界は中心線から係数A2と範囲の平均の積だけ離す() -> None:
    xbar, _ = xbar_r_limits(SUBGROUPS)
    # 群の大きさ 3 の A2 は 1.023。1.023 × 3 = 3.069
    assert xbar.upper == pytest.approx(34 / 3 + 3.069)
    assert xbar.lower == pytest.approx(34 / 3 - 3.069)


def test_R管理図の管理限界は範囲の平均の係数倍() -> None:
    _, r = xbar_r_limits(SUBGROUPS)
    # 群の大きさ 3 の D3 は 0、D4 は 2.574
    assert r.lower == 0
    assert r.upper == pytest.approx(7.722)


def test_群の大きさが7以上ならR管理図に下方管理限界がある() -> None:
    _, r = xbar_r_limits([[1, 2, 3, 4, 5, 6, 7], [2, 2, 2, 2, 2, 2, 4]])
    # 範囲の平均は 4、D3 は 0.076、D4 は 1.924
    assert r.lower == pytest.approx(0.304)
    assert r.upper == pytest.approx(7.696)


@pytest.mark.parametrize("size", [1, 11])
def test_群の大きさは2以上10以下(size: int) -> None:
    with pytest.raises(ValueError, match="群の大きさは 2 以上 10 以下"):
        xbar_r_limits([[1] * size, [2] * size])


@pytest.mark.parametrize("subgroups", [[], [[1, 2], [3]]])
def test_群を行にした表でなければ計算しない(subgroups: list[list[int]]) -> None:
    with pytest.raises(ValueError, match="群を行にした表"):
        xbar_r_limits(subgroups)
```

戻り値は、X̄ 管理図と R 管理図の 2 組の線（それぞれ `lower`・`center`・`upper`）です。係数の表は群の大きさ 2〜10 だけを持つので、表にない大きさと、群ごとに個数が違う表は、エラーにします。

<!-- replay: run -->
```text
ModuleNotFoundError: No module named 'practice.chapter10.control_chart'
```

`practice/chapter10/control_chart.py` に書きます。

<!-- replay: set practice/chapter10/control_chart.py -->
```python
"""X̄-R 管理図。群ごとの平均と範囲から、中心線と管理限界線を求める。"""

from collections.abc import Sequence
from dataclasses import dataclass

import numpy as np

# 群の大きさ -> (A2, D3, D4)。品質管理の教科書の係数表の値。
# D3 は、群の大きさが 6 以下では 0（下方管理限界を考えない）
CONTROL_CHART_FACTORS: dict[int, tuple[float, float, float]] = {
    2: (1.880, 0, 3.267),
    3: (1.023, 0, 2.574),
    4: (0.729, 0, 2.282),
    5: (0.577, 0, 2.114),
    6: (0.483, 0, 2.004),
    7: (0.419, 0.076, 1.924),
    8: (0.373, 0.136, 1.864),
    9: (0.337, 0.184, 1.816),
    10: (0.308, 0.223, 1.777),
}


@dataclass(frozen=True)
class ControlLimits:
    """管理図の 3 本の線。下方管理限界、中心線、上方管理限界。"""

    lower: float
    center: float
    upper: float


def xbar_r_limits(
    subgroups: Sequence[Sequence[float]],
) -> tuple[ControlLimits, ControlLimits]:
    """X̄ 管理図と R 管理図の線を、群の平均と範囲から求める。

    X̄ 管理図: 中心線 ± A2 × 範囲の平均。R 管理図: D3・D4 × 範囲の平均。
    """
    if len({len(group) for group in subgroups}) != 1:
        raise ValueError("測定値は、群を行にした表で渡さなければならない")
    data = np.asarray(subgroups, dtype=float)
    if data.shape[1] not in CONTROL_CHART_FACTORS:
        raise ValueError("群の大きさは 2 以上 10 以下でなければならない")
    a2, d3, d4 = CONTROL_CHART_FACTORS[data.shape[1]]
    grand_mean = float(data.mean(axis=1).mean())
    mean_range = float(np.ptp(data, axis=1).mean())
    xbar = ControlLimits(
        grand_mean - a2 * mean_range, grand_mean, grand_mean + a2 * mean_range
    )
    return xbar, ControlLimits(d3 * mean_range, mean_range, d4 * mean_range)
```

- `{len(group) for group in subgroups}` は、群の個数の **集合** です。集合は同じ値を 1 つにまとめるので、全部の群が同じ個数なら、要素は 1 つになります。空の表なら 0 個、個数の違う群があれば 2 個以上です
- `Sequence[Sequence[float]]` は、「リストのように順に並んだもの」の中に、さらに数が並んだもの（表）という型です。`list` と書くと、整数のリストの表 `list[list[int]]` を、型の検査が受け付けません
- `data.shape[1]` は、表の列の数、つまり群の大きさです

<!-- replay: run -->
```text
9 passed
```

### 管理限界の外に出た点

次は、外に出た点を探す関数です。小数の計算では、線とちょうど同じはずの値が、わずかにずれることがあります。この章では、線の上の点は外に出ていないとみなし、誤差で線をわずかに越えただけの点も、線の上として扱います。

<!-- replay: imports practice/chapter10/test_control_chart.py -->
```python
import pytest

from practice.chapter10.control_chart import (
    ControlLimits,
    out_of_control,
    xbar_r_limits,
)
```

<!-- replay: add practice/chapter10/test_control_chart.py -->
```python
def test_限界線の外に出た点の番号を1から数えて返す() -> None:
    limits = ControlLimits(lower=8, center=10, upper=12)
    assert out_of_control([10, 12.5, 7, 11], limits) == [2, 3]


def test_限界線の上の点は外に出ていないとみなす() -> None:
    limits = ControlLimits(lower=8, center=10, upper=12)
    assert out_of_control([8, 12], limits) == []
    # 0.1 + 0.2 は 0.30000000000000004 になるが、限界線 0.3 の上とみなす
    assert out_of_control([0.1 + 0.2], ControlLimits(0, 0.1, 0.3)) == []


def test_範囲が0でも下方管理限界0の外には出ない() -> None:
    assert out_of_control([0, 1], ControlLimits(0, 1, 2)) == []
```

3 つ目のテストは、群の値が全部同じで範囲が 0 になった日の R 管理図です。下方管理限界 0 の「上」なので、外には出ません。

<!-- replay: run -->
```text
ImportError: cannot import name 'out_of_control'
```

`practice/chapter10/control_chart.py` の先頭の `import` を書き換え、関数を足します。

<!-- replay: imports practice/chapter10/control_chart.py -->
```python
"""X̄-R 管理図。群ごとの平均と範囲から、中心線と管理限界線を求める。"""

import math
from collections.abc import Sequence
from dataclasses import dataclass

import numpy as np
```

<!-- replay: add practice/chapter10/control_chart.py -->
```python
def out_of_control(values: list[float], limits: ControlLimits) -> list[int]:
    """管理限界線の外に出た点の番号（1 から数える）。線の上の点は外としない。"""
    return [
        number
        for number, value in enumerate(values, start=1)
        if _beyond(value, limits.upper, 1) or _beyond(value, limits.lower, -1)
    ]


def _beyond(value: float, limit: float, direction: int) -> bool:
    """value が limit を direction の向き（1 は上、-1 は下）に越えたか。

    小数の誤差で線をわずかに越えただけなら、線の上とみなす。
    """
    return (value - limit) * direction > 0 and not math.isclose(value, limit)
```

- `enumerate(values, start=1)` は、番号を 1 から数えます。管理図の群の番号（日）に合わせるためです
- `(value - limit) * direction > 0` は、`direction` が 1 なら「上に越えた」、-1 なら「下に越えた」になります。上と下で同じ関数を使えます
- `math.isclose` は、2 つの値の大きさを基準に「十分近いか」を調べます。0.30000000000000004 と 0.3 は近いので、越えていないとみなします

<!-- replay: run -->
```text
12 passed
```

### 係数の表を SciPy で確かめる

係数の表は、手で打ち込んだ数です。打ち間違いを、表の作り方から確かめます。測定値が標準正規分布に従うとき、n 個の範囲の平均 d2 は、数値積分で求められます。X̄ 管理図の線は ±3σ/√n で、σ を $\bar{R}$ / d2 で見積もるので、A2 = 3 / (d2 × √n) になるはずです。D3・D4 は、乱数で作った範囲の平均と標準偏差から確かめます。

<!-- replay: imports practice/chapter10/test_control_chart.py -->
```python
import math

import numpy as np
import pytest
from scipy import integrate
from scipy.stats import norm

from practice.chapter10.control_chart import (
    CONTROL_CHART_FACTORS,
    ControlLimits,
    out_of_control,
    xbar_r_limits,
)
```

<!-- replay: add practice/chapter10/test_control_chart.py -->
```python
def _d2(size: int) -> float:
    """範囲の平均を標準偏差で割った値（正規分布の数値積分で求める）。"""

    def integrand(x: float) -> float:
        return float(1 - norm.cdf(x) ** size - (1 - norm.cdf(x)) ** size)

    value, _ = integrate.quad(integrand, -np.inf, np.inf)
    return float(value)


@pytest.mark.parametrize("size", range(2, 11))
def test_係数A2は正規分布から求めた値と表の桁まで一致する(size: int) -> None:
    a2, _, _ = CONTROL_CHART_FACTORS[size]
    assert a2 == pytest.approx(3 / (_d2(size) * math.sqrt(size)), abs=5e-4)


@pytest.mark.parametrize("size", range(2, 11))
def test_係数D3とD4は乱数で作った範囲のばらつきと合う(size: int) -> None:
    ranges = np.ptp(np.random.default_rng(1).normal(size=(200_000, size)), axis=1)
    spread = 3 * ranges.std() / ranges.mean()
    _, d3, d4 = CONTROL_CHART_FACTORS[size]
    assert d4 == pytest.approx(1 + spread, abs=0.01)
    assert d3 == pytest.approx(max(1 - spread, 0), abs=0.01)
```

- `integrate.quad(関数, 下端, 上端)` は、関数の数値積分を（値, 誤差の見積もり）の組で返します。`np.inf` は無限大です
- `_d2` の積分の中身は、「n 個のうち、x より大きいものと小さいものが、両方ある確率」です。これを足し合わせると、範囲の平均になります
- `np.random.default_rng(1)` は、NumPy の乱数の生成器です。`normal(size=(200_000, size))` で、標準正規分布の乱数の表を一度に作ります。第 8 章と同じく、種を決めているので、毎回同じ結果になります
- 係数の表は 3 桁なので、A2 は 0.0005 まで、乱数で確かめる D3・D4 は 0.01 までの差を許します

この 18 件は、実装を足さずにそのまま通ります。すでにある表を、別の作り方で確かめるテストだからです。

<!-- replay: run -->
```text
30 passed
```

### Red と Green: 抜取検査

`practice/chapter10/test_sampling.py` を作ります。

<!-- replay: imports practice/chapter10/test_sampling.py -->
```python
import pytest

from practice.chapter10.sampling import (
    acceptance_probability,
    consumer_risk,
    oc_curve,
    producer_risk,
)
```

<!-- replay: add practice/chapter10/test_sampling.py -->
```python
def test_不良がなければロットは必ず合格する() -> None:
    assert acceptance_probability(50, 1, 0) == 1


def test_合格判定個数0なら1個も不良を引かない確率() -> None:
    # 不良率 10% のロットから 10 個抜き取り、全部が良品である確率は 0.9 の 10 乗
    assert acceptance_probability(10, 0, 0.1) == pytest.approx(0.9**10)


def test_合格判定個数1なら不良が0個か1個の確率() -> None:
    # 0.9⁵ + 5 × 0.1 × 0.9⁴ = 0.59049 + 0.32805
    assert acceptance_probability(5, 1, 0.1) == pytest.approx(0.91854)


def test_全部が不良なら合格判定個数が抜取数より少ない限り不合格() -> None:
    assert acceptance_probability(5, 4, 1) == 0
    assert acceptance_probability(5, 5, 1) == 1


def test_OC曲線は不良率が上がるほど合格の確率が下がる() -> None:
    curve = oc_curve(50, 1, [0, 0.01, 0.05, 0.1])
    assert curve.tolist() == pytest.approx([1, 0.9106, 0.2794, 0.0338], abs=1e-4)


def test_生産者危険は良いロットが不合格になる確率() -> None:
    # 不良率 1% のロットを、抜取数 50、合格判定個数 1 で検査する
    assert producer_risk(50, 1, 0.01) == pytest.approx(0.0894, abs=1e-4)


def test_消費者危険は悪いロットが合格になる確率() -> None:
    # 不良率 10% のロットを、抜取数 50、合格判定個数 1 で検査する
    assert consumer_risk(50, 1, 0.1) == pytest.approx(0.0338, abs=1e-4)


def test_抜取数を増やすと2つの危険がともに下がる() -> None:
    assert producer_risk(100, 3, 0.01) < producer_risk(50, 1, 0.01)
    assert consumer_risk(100, 3, 0.1) < consumer_risk(50, 1, 0.1)


@pytest.mark.parametrize(("size", "number"), [(0, 0), (5, 6), (5, -1)])
def test_合格判定個数は0以上抜取数以下(size: int, number: int) -> None:
    with pytest.raises(ValueError, match="抜取数は 1 以上"):
        acceptance_probability(size, number, 0.1)


@pytest.mark.parametrize("rate", [-0.1, 1.1])
def test_不良率は0以上1以下(rate: float) -> None:
    with pytest.raises(ValueError, match="不良率は 0 以上 1 以下"):
        acceptance_probability(50, 1, rate)
```

<!-- replay: run -->
```text
ModuleNotFoundError: No module named 'practice.chapter10.sampling'
```

<!-- replay: set practice/chapter10/sampling.py -->
```python
"""抜取検査。二項分布で、ロットが合格する確率（OC 曲線）と、2 つの危険を求める。"""

import numpy as np
from scipy.stats import binom


def acceptance_probability(
    sample_size: int, acceptance_number: int, defect_rate: float
) -> float:
    """不良率 defect_rate のロットから sample_size 個を抜き取り、不良が
    acceptance_number 個以下でロットが合格する確率（二項分布の累積確率）。
    """
    if not 0 <= acceptance_number <= sample_size or sample_size < 1:
        raise ValueError("抜取数は 1 以上、合格判定個数は 0 以上抜取数以下にする")
    if not 0 <= defect_rate <= 1:
        raise ValueError("不良率は 0 以上 1 以下でなければならない")
    return float(binom.cdf(acceptance_number, sample_size, defect_rate))


def oc_curve(
    sample_size: int, acceptance_number: int, defect_rates: list[float]
) -> np.ndarray:
    """OC 曲線。不良率ごとの、ロットが合格する確率。"""
    return np.array(
        [
            acceptance_probability(sample_size, acceptance_number, rate)
            for rate in defect_rates
        ]
    )


def producer_risk(sample_size: int, acceptance_number: int, good_rate: float) -> float:
    """生産者危険 α。合格させたい不良率 good_rate のロットが、不合格になる確率。"""
    return 1 - acceptance_probability(sample_size, acceptance_number, good_rate)


def consumer_risk(sample_size: int, acceptance_number: int, bad_rate: float) -> float:
    """消費者危険 β。不合格にしたい不良率 bad_rate のロットが、合格になる確率。"""
    return acceptance_probability(sample_size, acceptance_number, bad_rate)
```

10.3 の L(p) の式の Σ は、`binom.cdf` の 1 行になります。生産者危険と消費者危険は、どちらも `acceptance_probability` を呼ぶだけで、違いは「1 から引くか」だけです。

<!-- replay: run -->
```text
43 passed
```

### 図

`lib/chapter10/plot.py` には、3 つの図の関数があります。

- `plot_control_chart()` は、`plt.subplots(2, 1, sharex=True)` で、縦に 2 枚のグラフを並べ、横軸（群の番号）をそろえます。2 枚とも描き方は同じなので、1 枚を描く `_draw_chart` を 2 回呼びます。外に出た点は、`out_of_control` で探して、`ax.scatter` で×印を打ちます
- `plot_histogram()` は、`ax.hist` で 100 個の測定値の分布を描き、`ax.axvline` で規格の上限と下限の縦線を引きます
- `plot_oc_curve(sample_size, acceptance_number)` は、不良率 0〜0.2 の 201 点で OC 曲線を描き、題名に α と β を書きます


`np.linspace(0, 0.2, 201)` は、0 から 0.2 までを、両端を含めて 201 個に等しく区切った配列です。図のテスト（`test/chapter10/test_plot.py`）は、管理図の 3 本の線の高さと×印の位置、ヒストグラムの個数、OC 曲線が右下がりであることと題名の α・β を確かめます。

### Refactor

管理図の上と下の判定は `_beyond` の 1 つに、2 つの危険の計算は `acceptance_probability` の 1 つにまとめたので、式は 1 か所にしかありません。係数の表は打ち込んだ数ですが、別の作り方（数値積分と乱数）で確かめるテストがあるので、打ち間違いを見逃しません。完成形は `lib/chapter10/` で、`load_inspection`（工場の検査の記録 `data/factory_inspection.csv` を、20 行 5 列の配列として読み込む関数）もあります。完成形のテストには、自分で書いたものに、線を書き換えられないこと・抜取数 1 の境界・読み込みのテストと、工場の記録で第 17 群だけが管理限界の外に出ることのテストと、図のテストを足しています。

```bash
uv run pytest test/chapter10
```

```text
60 passed
```

### 予想の答え合わせ

次の内容を `practice/chapter10/answer.py` に保存して、`uv run python -m practice.chapter10.answer` で実行します。

```python
from lib.chapter10.control_chart import CONTROL_CHART_FACTORS
from lib.chapter10.sampling import acceptance_probability, consumer_risk, producer_risk

a2, _, _ = CONTROL_CHART_FACTORS[5]
print(f"上方管理限界 {50 + a2 * 0.2:.3f} mm")
print(f"合格の確率 {acceptance_probability(10, 0, 0.1):.3f}")
for c in [1, 3]:
    alpha, beta = producer_risk(50, c, 0.01), consumer_risk(50, c, 0.1)
    print(f"c={c} α {alpha:.3f} β {beta:.3f}")
```

```text
上方管理限界 50.115 mm
合格の確率 0.349
c=1 α 0.089 β 0.034
c=3 α 0.002 β 0.250
```

- 1 つ目の問い: 50.00 + 0.577 × 0.20 = 50.115 mm です。規格の上限（たとえば 50.50 mm）よりずっと内側に線が引かれます
- 2 つ目の問い: 10 個全部が良品である確率で、0.9<sup>10</sup> ≒ 0.349、およそ **35%** です。不良率 10% の悪いロットが、3 回に 1 回ほど合格してしまいます
- 3 つ目の問い: 合格判定個数を増やすと、合格しやすくなるので、**生産者危険は下がり**（0.089 → 0.002）、**消費者危険は上がります**（0.034 → 0.250）。2 つの危険を同時に下げるには、抜取数を増やします

### ノートブックで試す

`notebooks/ch10_scipy_and_quality_control.ipynb` を開き（起動は `uv run jupyter lab --notebook-dir notebooks`）、Run All Cells で実行します。抜取数と合格判定個数をスライダーで動かします。合格判定個数 1 のまま抜取数を 100 にすると、曲線は左に寄り、生産者危険は 0.264 に上がります。抜取数 100、合格判定個数 3 にすると、2 つの危険はどちらも 0.02 未満になります。

## 10.5 規則で言うと

1. **管理限界は工程の実力から、規格は使い方から決まる。** 管理図は異常原因を、ヒストグラムは規格との関係を見る
2. **抜取検査は、2 つの危険の取引である。** 合格判定個数を動かすと α と β は逆に動き、両方を下げるには抜取数を増やす
3. **手で打ち込んだ表は、別の作り方で確かめる**

| 混同しやすい点 | 違い（コードで言うと） |
| :--- | :--- |
| 管理限界と規格 | 管理限界は `xbar_r_limits` が測定値から計算します。規格は、図の関数の定数 `SPEC_LOWER`・`SPEC_UPPER` で、測定値によりません |
| 生産者危険と消費者危険 | `producer_risk` は良いロットの「1 − 合格の確率」、`consumer_risk` は悪いロットの「合格の確率」です |
| 第 9 章の α と、この章の α | 第 9 章は指数平滑法の平滑化定数、この章は生産者危険（第 1 種の誤りの確率）です |
| `binom.cdf` と `binom.pmf` | `cdf` は「c 個以下」の確率の和、`pmf` は「ちょうど k 個」の確率です。合格の確率は `cdf` です |
| `axis=1` と `axis=0` | この章の表は行が群なので、群ごとの平均と範囲は `axis=1`（行ごと）です |

**このモデルが成り立たない場面**: 管理図の係数は、測定値が正規分布に従い、群の中の値が互いに関係ないことを前提にしています。工具の摩耗で値が少しずつ動く工程では、群の中の値も似通い、線が狭くなりすぎることがあります。また、管理限界は、異常のない期間のデータで引き直すのが本来の手順です。この章は、第 17 群を含めた線で 1 回だけ判定しています。抜取検査の二項分布は、ロットが抜取数に比べて十分大きいときの近似です。ロットが小さいときは、抜き取るたびに残りの不良率が変わるので、超幾何分布で計算します。

## 10.6 練習問題

| 種類 | 問題 |
| :--- | :--- |
| 想起 | 本文を閉じて、X̄ 管理図と R 管理図の線の式と、生産者危険・消費者危険の意味を、紙に書いてください |
| 生成 | 工程能力指数 Cp =（規格の上限 − 規格の下限）÷（6 × 標準偏差）を返す関数 `process_capability(upper, lower, std)` を、テストから書いてください。Cp が 1 より大きいほど、ばらつきに比べて規格に余裕があります |
| 多様 | 抜取数 20 個、合格判定個数 1 個で、不良率 5% のロットが合格する確率を、手で計算してから確かめてください |
| 交互 | 第 9 章の復習です。製品 A の最初の 3 か月の需要は 395、422、473 個でした。直近 3 か月の移動平均で、4 か月目の需要を予測すると何個ですか |

??? note "解答（先に自分で取り組んでから、開いてください）"

    **想起**: 10.1 の「式とコードの対応」と、10.3 の表と見比べます。

    **生成**: 標準偏差が 0 以下では割り算ができないので、エラーにするテストも書けると、なおよいです。

    ```python
    def process_capability(upper: float, lower: float, std: float) -> float:
        return (upper - lower) / (6 * std)


    def test_規格の幅を6標準偏差で割る() -> None:
        # (50.5 − 49.5) ÷ (6 × 0.1) = 1.666…
        assert process_capability(50.5, 49.5, 0.1) == pytest.approx(5 / 3)
    ```

    **多様**: 0.95<sup>20</sup> + 20 × 0.05 × 0.95<sup>19</sup> ≒ 0.358 + 0.377 = 0.736 です。

    ```python
    def test_多様の解答() -> None:
        assert acceptance_probability(20, 1, 0.05) == pytest.approx(0.736, abs=1e-3)
    ```

    **交互**: (395 + 422 + 473) ÷ 3 = 430 個です。

    ```python
    def test_交互の解答() -> None:
        assert moving_average([395, 422, 473], 3)[-1] == pytest.approx(430)
    ```

## 10.7 振り返り

- 予想は当たりましたか。3 つ目の問いで、α と β の動きを逆に答えた人は、OC 曲線が右に動くと、良いロットと悪いロットの位置で、曲線の高さがどう変わるかを図で確かめてください
- この章のテストのうち、手で計算した値を確かめたものと、別の作り方の値と比べたものを、1 つずつ挙げてください

## 10.8 まとめ

- NumPy の `axis` で群ごとの平均と範囲を求め、X̄-R 管理図の線を引いて、異常な群を見つけた
- 係数の表を、SciPy の数値積分と NumPy の乱数で確かめた
- SciPy の二項分布で、抜取検査の OC 曲線と、生産者危険・消費者危険を計算した
- 品質の考え方、QC 7 つ道具、仮説検定との対応、HACCP の 7 原則 12 手順を整理した

第 11 章では、pandas を使って、店舗の POS データを分析します。
