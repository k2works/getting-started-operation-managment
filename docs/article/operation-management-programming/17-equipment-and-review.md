---
type: Article
title: "第 17 章: 設備の効率と信頼性"
description: "設備総合効率を時間稼働率・性能稼働率・良品率の掛け算で求め、負荷時間がロスで削られる様子を横棒グラフにする。MTBF・MTTR・可用率と故障強度率を計算し、第 4 部の到達チェックで第 14〜17 章を確かめる。"
tags: [article,operation-management-programming,python]
status: draft
generated: { by: claude-code, at: 2026-12-03T00:00:00Z }
---

# 第 17 章: 設備の効率と信頼性

## 17.1 この章の地図

第 4 部の最後の章です。第 14〜16 章で、工場の日程と配置を決めました。この章では、決めたとおりに設備が動いているかを数で表します。設備が生んだ価値の時間を、3 つの率の掛け算で表す **設備総合効率** と、故障のしにくさ・直しやすさを表す **MTBF・MTTR・可用率** を計算します。新しい Python の道具は使わず、これまでの関数とテストの書き方で組み立てます。章の終わりに、第 4 部の **到達チェック** があります。

![負荷時間が停止・性能・不良のロスで削られていく横棒グラフ](images/ch17-time-losses.png)

図は、ある設備の 1 日（負荷時間 480 分）が、ロスで削られていく様子です。上から、負荷時間、止まらずに動いた **稼働時間**、基準の速さで作ったとすれば要る **正味稼働時間**、良品を作った時間である **価値稼働時間** です。オレンジの部分が、それぞれのロスです。価値稼働時間 342 分は、負荷時間の 71.2% で、これが設備総合効率です。

| 項目 | 内容 |
| :--- | :--- |
| 運営管理の題材 | 保全活動（予防保全・事後保全・改良保全・保全予防）、設備総合効率と 3 つのロス、MTBF・MTTR・可用率、故障強度率と故障度数率、TPM。環境（環境基本法、循環型社会形成推進基本法の優先順位、3R、ゼロエミッション、LCA）、生産情報システム |
| 新しく使う Python | なし（総合） |
| あわせて出てくる | `*` でタプルを引数に展開する呼び出し、関数を確かめのためだけに呼ぶ書き方 |
| ファイル | 実装: `lib/chapter17/effectiveness.py`、`lib/chapter17/reliability.py`、`lib/chapter17/plot.py`（図）／テスト: `test/chapter17/`（自分で書くときは `practice/chapter17/`） |
| 前提 | [第 1 章](01-preparation-and-first-test.md) の割合を返す関数、[第 4 章](04-functions-and-standard-time.md) の IE の体系、[第 15 章](15-sorting-and-scheduling.md) の負荷と能力 |

### 式とコードの対応

| 運営管理の式 | コードの名前 |
| :--- | :--- |
| 時間稼働率 = (負荷時間 − 停止時間) ÷ 負荷時間 | `time_availability` |
| 性能稼働率 = 基準サイクルタイム × 加工数 ÷ 稼働時間 | `performance_rate` |
| 良品率 = 良品の数 ÷ 加工数 | `quality_rate` |
| 設備総合効率 = 時間稼働率 × 性能稼働率 × 良品率 | `overall_equipment_effectiveness` |
| 稼働時間・正味稼働時間・価値稼働時間 | `time_breakdown` |
| MTBF = 動いた時間の合計 ÷ 故障の回数、MTTR = 修理の時間の合計 ÷ 修理の回数 | `mtbf`、`mttr` |
| 可用率 = MTBF ÷ (MTBF + MTTR) | `availability` |
| 故障強度率 = 故障停止時間 ÷ 負荷時間、故障度数率 = 故障停止回数 ÷ 負荷時間 | `failure_intensity`、`failure_frequency` |

## 17.2 予想する

紙で答えてから、先へ進みます。

1. 負荷時間 400 分、停止 40 分、基準サイクルタイム 0.4 分で 720 個を作り、684 個が良品でした。設備総合効率はいくつですか
2. MTBF が 95 時間、MTTR が 5 時間の設備の可用率はいくつですか
3. 負荷時間 480 分の中で、60 分の故障が 1 回あった設備と、6 分の故障が 10 回あった設備では、故障強度率と故障度数率は、それぞれどちらが大きいですか

## 17.3 設備を動かし続ける

### 保全活動

設備の働きを保つ活動を **保全** と呼びます。

| 保全 | 内容 |
| :--- | :--- |
| **予防保全** | 故障する前に手を打つ。決めた期間ごとに行う **時間基準保全**（TBM）と、設備の状態を測って劣化の兆しで行う **状態基準保全**（CBM）がある |
| **事後保全** | 故障してから直す。止まっても影響の小さい設備に向く |
| **改良保全** | 故障しにくく、直しやすいように、設備そのものを改良する |
| **保全予防** | 新しい設備を設計する段階で、保全しやすさを作り込む |

**TPM**（全員参加の生産保全）は、設備を使う作業者も、日常の点検・給油・清掃（**自主保全**）を受け持ち、全員で故障や不良のロスをなくす活動です。

### 設備総合効率と時間の削られ方

設備が動くべき時間を **負荷時間** と呼びます。負荷時間は、3 種類のロスで削られます。

1. **停止ロス**（故障、段取り替えなど）を引くと、**稼働時間** が残る。稼働時間 ÷ 負荷時間が **時間稼働率**
2. **性能ロス**（速度の低下、短い停止の繰り返しなど）を引くと、**正味稼働時間** が残る。正味稼働時間（基準サイクルタイム × 加工数）÷ 稼働時間が **性能稼働率**
3. **不良ロス**（不良品と手直し）を引くと、**価値稼働時間** が残る。良品の数 ÷ 加工数が **良品率**

**設備総合効率** は、3 つの率の掛け算で、価値稼働時間 ÷ 負荷時間と同じ値になります。性能稼働率は、さらに速度稼働率（基準の速さと実際の速さの比）と正味稼働率（一定の速さで動いた時間の割合）の掛け算に分けることもあります。

### 信頼性と保全性

設備が故障しにくい性質を **信頼性**、故障しても早く直せる性質を **保全性** と呼びます。

- **MTBF**（平均故障間動作時間）: 故障から次の故障までに動いた時間の平均。長いほど故障しにくい
- **MTTR**（平均修復時間）: 1 回の修理にかかった時間の平均。短いほど直しやすい
- **可用率**: MTBF ÷ (MTBF + MTTR)。使いたいときに使える時間の割合
- **故障強度率**: 故障で止まった時間の合計 ÷ 負荷時間の合計（× 100 で %）。止まった **長さ** の割合
- **故障度数率**: 故障で止まった回数 ÷ 負荷時間の合計（× 100 で %）。止まった **回数** の割合

用語の正確な定義は、JIS Z 8115（ディペンダビリティ用語）で確かめてください。

### 環境と生産情報システム

**環境基本法** は、環境の保全の基本の考え方を定めた法律です。**循環型社会形成推進基本法** は、廃棄物と資源の扱いに、**発生抑制 → 再使用 → 再生利用 → 熱回収 → 適正処分** の優先順位を示しています。前の 3 つが **3R**（リデュース・リユース・リサイクル）です。工場から出る廃棄物を、ほかの産業の原料にするなどしてゼロに近づける考え方を **ゼロエミッション**、製品の原料から廃棄までの環境への影響をまとめて評価する方法を **LCA**（ライフサイクルアセスメント）と呼びます。法律の細部と改正は、条文で確かめてください。

設計と生産には、コンピュータの仕組みも使います。**CAD** は設計、**CAE** は設計の解析（強さや熱のシミュレーション）、**CAM** は加工のプログラムづくり、**PDM** は図面と部品表などの製品データの管理です。数値で工作機械を動かす **NC** から、複数の機械と搬送をまとめた **FMC**・**FMS**、工場全体を情報でつなぐ **CIM** へ広がり、企業の間の供給の流れ全体を管理するのが **SCM** です。

## 17.4 プログラミング

### Red と Green: 3 つの率

`practice/chapter17/` を作り、`practice/chapter17/test_effectiveness.py` にテストを書きます。

<!-- replay: imports practice/chapter17/test_effectiveness.py -->
```python
import pytest

from practice.chapter17.effectiveness import (
    performance_rate,
    quality_rate,
    time_availability,
)

# 1 日の例: 負荷時間 480 分、停止 60 分、基準サイクルタイム 0.5 分、加工 720 個、良品 684 個（引数の順）
DAY = (480, 60, 0.5, 720, 684)
```

<!-- replay: add practice/chapter17/test_effectiveness.py -->
```python
def test_時間稼働率は負荷時間のうち止まらずに動いた割合() -> None:
    assert time_availability(480, 60) == 0.875
    assert time_availability(480, 0) == 1


def test_性能稼働率は基準の速さで作った時間を稼働時間で割る() -> None:
    assert performance_rate(0.5, 720, 420) == pytest.approx(360 / 420)
    assert performance_rate(0.5, 840, 420) == 1


def test_良品率は良品の数を加工した数で割る() -> None:
    assert quality_rate(684, 720) == 0.95
    assert quality_rate(720, 720) == 1


@pytest.mark.parametrize(("loading", "downtime"), [(0, 0), (480, -1), (480, 481)])
def test_負荷時間は正_停止時間は0以上で負荷時間以下(
    loading: float, downtime: float
) -> None:
    with pytest.raises(ValueError, match="時間"):
        time_availability(loading, downtime)


@pytest.mark.parametrize(
    ("cycle", "processed", "operating"),
    [(0.5, 720, 0), (-0.5, 720, 420), (0.5, 900, 420)],
)
def test_基準の速さで作った時間は稼働時間を超えない(
    cycle: float, processed: int, operating: float
) -> None:
    with pytest.raises(ValueError, match="稼働時間"):
        performance_rate(cycle, processed, operating)


@pytest.mark.parametrize(("good", "processed"), [(1, 0), (-1, 720), (721, 720)])
def test_良品は0個以上で加工した数以下(good: int, processed: int) -> None:
    with pytest.raises(ValueError, match="良品"):
        quality_rate(good, processed)
```

- 性能稼働率は、記録の誤りで 1 を超えることがあります（基準サイクルタイムが古い、加工数の数え違いなど）。1 を超える値は計算せず、エラーにします

<!-- replay: run -->
```text
ModuleNotFoundError: No module named 'practice.chapter17.effectiveness'
```

<!-- replay: set practice/chapter17/effectiveness.py -->
```python
"""設備総合効率。時間稼働率、性能稼働率、良品率と、ロスで削られる時間。"""


def time_availability(loading_time: float, downtime: float) -> float:
    """時間稼働率 = (負荷時間 − 停止時間) ÷ 負荷時間。"""
    if loading_time <= 0 or not 0 <= downtime <= loading_time:
        raise ValueError(
            "負荷時間は正、停止時間は 0 以上で負荷時間以下でなければならない"
        )
    return (loading_time - downtime) / loading_time


def performance_rate(cycle: float, processed: int, operating_time: float) -> float:
    """性能稼働率 = 基準サイクルタイム × 加工数 ÷ 稼働時間。"""
    net = cycle * processed
    if cycle <= 0 or processed < 0 or not 0 <= net <= operating_time:
        raise ValueError(
            "基準サイクルタイムは正、加工数は 0 以上で、"
            "基準の速さで作った時間は稼働時間以下でなければならない"
        )
    return net / operating_time


def quality_rate(good: int, processed: int) -> float:
    """良品率 = 良品の数 ÷ 加工数。"""
    if processed <= 0 or not 0 <= good <= processed:
        raise ValueError("加工数は正、良品は 0 個以上で加工数以下でなければならない")
    return good / processed
```

- `not 0 <= downtime <= loading_time` のように、範囲の確かめは比べる式を続けて書けます
- 長いエラーの文は、`(…)` の中に文字列を並べると、1 つの文字列につながります

<!-- replay: run -->
```text
12 passed
```

### 設備総合効率と時間の内訳

<!-- replay: imports practice/chapter17/test_effectiveness.py -->
```python
import pytest

from practice.chapter17.effectiveness import (
    overall_equipment_effectiveness,
    performance_rate,
    quality_rate,
    time_availability,
    time_breakdown,
)
```

<!-- replay: add practice/chapter17/test_effectiveness.py -->
```python
def test_設備総合効率は3つの率の掛け算() -> None:
    assert overall_equipment_effectiveness(*DAY) == pytest.approx(0.7125)


def test_設備総合効率は価値を生んだ時間を負荷時間で割ったものと同じ() -> None:
    times = time_breakdown(*DAY)
    oee = overall_equipment_effectiveness(*DAY)
    assert oee == pytest.approx(times["value"] / times["loading"])


def test_時間は停止_性能_不良のロスで削られる() -> None:
    assert time_breakdown(*DAY) == {
        "loading": 480,
        "operating": 420,
        "net": 360,
        "value": 342,
    }
```

- `f(*DAY)` は、タプルの 5 つの値を、順に 5 つの引数として渡します
- 2 つ目のテストは、3 つの率の掛け算と、価値稼働時間 ÷ 負荷時間が同じになることを確かめます。2 つの見方が食い違えば、どちらかの式が間違っています

<!-- replay: run -->
```text
ImportError: cannot import name 'overall_equipment_effectiveness'
```

<!-- replay: add practice/chapter17/effectiveness.py -->
```python
def overall_equipment_effectiveness(
    loading: float, downtime: float, cycle: float, processed: int, good: int
) -> float:
    """設備総合効率 = 時間稼働率 × 性能稼働率 × 良品率。"""
    operating = loading - downtime
    return (
        time_availability(loading, downtime)
        * performance_rate(cycle, processed, operating)
        * quality_rate(good, processed)
    )


def time_breakdown(
    loading: float, downtime: float, cycle: float, processed: int, good: int
) -> dict[str, float]:
    """負荷時間が、停止・性能・不良のロスで削られて残る時間。

    稼働時間（operating）、正味稼働時間（net）、価値稼働時間（value）を返す。
    """
    overall_equipment_effectiveness(loading, downtime, cycle, processed, good)
    return {
        "loading": loading,
        "operating": loading - downtime,
        "net": cycle * processed,
        "value": cycle * good,
    }
```

- `time_breakdown` は、最初に `overall_equipment_effectiveness` を呼び、結果は使いません。3 つの率の確かめを、もう一度書かずに済ませるためです

<!-- replay: run -->
```text
15 passed
```

### MTBF、MTTR、可用率、故障強度率

`practice/chapter17/test_reliability.py` を作ります。

<!-- replay: imports practice/chapter17/test_reliability.py -->
```python
import pytest

from practice.chapter17.reliability import (
    availability,
    failure_frequency,
    failure_intensity,
    mtbf,
    mttr,
)
```

<!-- replay: add practice/chapter17/test_reliability.py -->
```python
def test_MTBFは動いた時間の合計を故障の回数で割る() -> None:
    assert mtbf(operating_time=900, failures=3) == 300


def test_MTTRは修理の時間の合計を修理の回数で割る() -> None:
    assert mttr(repair_time=60, repairs=3) == 20


def test_可用率はMTBFをMTBFとMTTRの和で割る() -> None:
    assert availability(300, 20) == pytest.approx(300 / 320)
    assert availability(300, 0) == 1


def test_故障強度率は故障で止まった時間の負荷時間に対する割合() -> None:
    assert failure_intensity(downtime=12, loading_time=480) == 0.025


def test_故障度数率は故障で止まった回数の負荷時間に対する割合() -> None:
    assert failure_frequency(failures=3, loading_time=480) == 0.00625


@pytest.mark.parametrize(("time", "count"), [(900, 0), (-1, 3)])
def test_時間は0以上_回数は正でなければならない(time: float, count: int) -> None:
    with pytest.raises(ValueError, match="回数"):
        mtbf(time, count)
    with pytest.raises(ValueError, match="回数"):
        mttr(time, count)


@pytest.mark.parametrize(("up", "repair"), [(0, 20), (300, -1)])
def test_可用率のMTBFは正_MTTRは0以上(up: float, repair: float) -> None:
    with pytest.raises(ValueError, match="MTBF"):
        availability(up, repair)


@pytest.mark.parametrize(("amount", "loading"), [(12, 0), (-1, 480)])
def test_負荷時間は正_故障の時間と回数は0以上(amount: float, loading: float) -> None:
    with pytest.raises(ValueError, match="負荷時間"):
        failure_intensity(amount, loading)
    with pytest.raises(ValueError, match="負荷時間"):
        failure_frequency(int(amount), loading)
```

<!-- replay: run -->
```text
ModuleNotFoundError: No module named 'practice.chapter17.reliability'
```

<!-- replay: set practice/chapter17/reliability.py -->
```python
"""設備の信頼性と保全性。MTBF、MTTR、可用率、故障強度率、故障度数率。"""


def _per_count(total: float, count: int) -> float:
    if total < 0 or count <= 0:
        raise ValueError("時間は 0 以上、回数は正でなければならない")
    return total / count


def mtbf(operating_time: float, failures: int) -> float:
    """平均故障間動作時間（MTBF）= 動いた時間の合計 ÷ 故障の回数。"""
    return _per_count(operating_time, failures)


def mttr(repair_time: float, repairs: int) -> float:
    """平均修復時間（MTTR）= 修理にかかった時間の合計 ÷ 修理の回数。"""
    return _per_count(repair_time, repairs)


def availability(mean_up: float, mean_repair: float) -> float:
    """可用率 = MTBF ÷ (MTBF + MTTR)。"""
    if mean_up <= 0 or mean_repair < 0:
        raise ValueError("MTBF は正、MTTR は 0 以上でなければならない")
    return mean_up / (mean_up + mean_repair)


def _per_loading(amount: float, loading_time: float) -> float:
    if loading_time <= 0 or amount < 0:
        raise ValueError("負荷時間は正、故障の時間と回数は 0 以上でなければならない")
    return amount / loading_time


def failure_intensity(downtime: float, loading_time: float) -> float:
    """故障強度率 = 故障で止まった時間の合計 ÷ 負荷時間の合計（× 100 で %）。"""
    return _per_loading(downtime, loading_time)


def failure_frequency(failures: int, loading_time: float) -> float:
    """故障度数率 = 故障で止まった回数 ÷ 負荷時間の合計（× 100 で %）。"""
    return _per_loading(failures, loading_time)
```

- MTBF と MTTR は、どちらも「合計 ÷ 回数」なので、確かめと割り算を `_per_count` にまとめます。故障強度率と故障度数率も、`_per_loading` にまとめます
- 可用率の引数は `mean_up` と `mean_repair` にしています。`mtbf` と書くと、同じ名前の関数が使えなくなるからです

<!-- replay: run -->
```text
26 passed
```

### 図

`lib/chapter17/plot.py` の `plot_time_losses(downtime, good)` は、例の 1 日（定数 `LOADING_TIME`、`CYCLE_TIME`、`PROCESSED`）の停止時間と良品の数を差し替え、時間の削られ方を描きます。

- 行ごとに、残る時間（青）の横棒と、その右に続くロス（オレンジ）の横棒を、`barh` の `left` で並べます（第 15 章）
- 前の行の時間を `before` に持ち、次の行で「前の時間 − 残る時間」をロスとして描きます

図のテスト（`test/chapter17/test_plot.py`）は、棒の数と幅、ロスの棒の位置、題名の設備総合効率を確かめます。

### Refactor

3 つの率の確かめは各関数に、時間の内訳の確かめは設備総合効率に、信頼性の割り算は `_per_count` と `_per_loading` にまとめています。完成形は `lib/chapter17/` で、完成形のテストには、自分で書いたものに、境界の値のテスト（停止時間が負荷時間と同じ、加工数 0、良品 0、小数の MTTR）と、図のテストを足しています。

```bash
uv run pytest test/chapter17
```

```text
34 passed
```

### 予想の答え合わせ

次の内容を `practice/chapter17/answer.py` に保存して、`uv run python -m practice.chapter17.answer` で実行します。

```python
from lib.chapter17.effectiveness import overall_equipment_effectiveness
from lib.chapter17.reliability import availability, failure_frequency, failure_intensity

print(round(overall_equipment_effectiveness(400, 40, 0.4, 720, 684), 3))
print(availability(95, 5))
print(
    round(failure_intensity(60, 480) * 100, 2),
    round(failure_intensity(6 * 10, 480) * 100, 2),
    round(failure_frequency(1, 480) * 100, 2),
    round(failure_frequency(10, 480) * 100, 2),
)
```

```text
0.684
0.95
12.5 12.5 0.21 2.08
```

- 1 つ目の問い: 時間稼働率 360 ÷ 400 = 0.9、性能稼働率 0.4 × 720 ÷ 360 = 0.8、良品率 684 ÷ 720 = 0.95 で、掛けて **0.684** です
- 2 つ目の問い: 95 ÷ (95 + 5) = **0.95** です
- 3 つ目の問い: 止まった時間はどちらも 60 分なので、故障強度率は **同じ**（12.5%）です。回数は 10 倍なので、故障度数率は **6 分の故障が 10 回の設備** が大きくなります

### ノートブックで試す

`notebooks/ch17_equipment_and_review.ipynb` を開き（起動は `uv run jupyter lab --notebook-dir notebooks`）、Run All Cells で実行します。停止時間と良品の数をスライダーで動かします。停止時間を 0 にしても、加工数が同じなら、止まらなかった時間はそのまま性能のロスに回り、設備総合効率は上がりません。

## 17.5 規則で言うと

1. **設備総合効率は、時間・性能・良品の 3 つの率の掛け算で、価値稼働時間 ÷ 負荷時間と同じ**
2. **ロスは、どの段で削られたかに分けて数える。** 停止だけを減らしても、遅く動けば効率は上がらない
3. **故障は、時間の長さと回数の両方で見る**

| 混同しやすい点 | 違い（コードで言うと） |
| :--- | :--- |
| 時間稼働率と可用率 | 時間稼働率（`time_availability`）は 1 日などの負荷時間の中の割合、可用率（`availability`）は MTBF と MTTR から求める、使いたいときに使える割合です |
| 性能稼働率と良品率 | 性能稼働率（`performance_rate`）は速さ、良品率（`quality_rate`）は品質のロスを表します |
| 故障強度率と故障度数率 | 強度率（`failure_intensity`）は止まった時間、度数率（`failure_frequency`）は止まった回数を、負荷時間で割ります |
| MTBF と MTTR | MTBF は長いほど、MTTR は短いほど、よい設備です |
| 予防保全と保全予防 | 予防保全はいまある設備の故障を防ぐ保全、保全予防は新しい設備の設計で保全しやすさを作り込むことです |

**このモデルが成り立たない場面**: 設備総合効率は、基準サイクルタイムが品種によらず 1 つの場合の式です。品種ごとに基準サイクルタイムが違うときは、品種ごとの基準サイクルタイム × 加工数を合計して正味稼働時間にします。MTBF と可用率は、故障の起こりやすさが時間によらず一定であることを前提にした平均で、使い始めや古くなった設備の故障の増え方は表しません。

## 17.6 練習問題

| 種類 | 問題 |
| :--- | :--- |
| 想起 | 本文を閉じて、負荷時間から価値稼働時間までの時間の名前と、その間の 3 つのロス、3 つの率の式を、紙に書いてください |
| 生成 | 故障までに動いた時間のリストと、修理の時間のリストから、可用率を返す関数 `availability_from_log(up_times, repair_times)` を、テストから書いてください |
| 多様 | 例の 1 日（停止 60 分）で、不良をなくして良品を 720 個にすると、設備総合効率はいくつになりますか。それ以上に上げるには、何を変えればよいですか |
| 交互 | 第 16 章の復習です。機能 100、コスト 100 の製品を、機能 100、コスト 80 に変えると、価値を上げる 4 つの型のどれにあたりますか |

??? note "解答（先に自分で取り組んでから、開いてください）"

    **想起**: 17.3 の「設備総合効率と時間の削られ方」と見比べます。

    **生成**: 動いた時間と修理の時間を合計し、`mtbf` と `mttr` に渡します。

    ```python
    def availability_from_log(
        up_times: list[float], repair_times: list[float]
    ) -> float:
        up = mtbf(sum(up_times), len(up_times))
        repair = mttr(sum(repair_times), len(repair_times))
        return availability(up, repair)


    def test_記録から可用率を求める() -> None:
        assert availability_from_log([100, 140, 60], [5, 10, 15]) == 100 / 110
    ```

    **多様**: **0.75** です。時間稼働率 0.875 × 性能稼働率 0.857… × 良品率 1 です。さらに上げるには、停止時間を減らすか、同じ稼働時間で多く作る（性能のロスを減らす）必要があります。

    ```python
    def test_多様の解答() -> None:
        oee = overall_equipment_effectiveness(LOADING_TIME, 60, CYCLE_TIME, 720, 720)
        assert oee == 0.75
    ```

    **交互**: 機能を保ってコストを下げているので、**機能を保ちコストを下げる** 型です。

    ```python
    def test_交互の解答() -> None:
        assert improvement_pattern((100, 100), (100, 80)) == "機能を保ちコストを下げる"
    ```

### 到達チェック

第 4 部の終わりです。ノートを閉じて、白紙に書き出してください。書けなかった項目は、該当する章に戻ります。

1. IE の体系（方法研究と作業測定）と、それぞれの手法（[第 4 章](04-functions-and-standard-time.md)）
2. PERT のクリティカルパスの求め方（[第 14 章](14-graph-and-pert.md)）
3. ジョンソン法の手順（[第 15 章](15-sorting-and-scheduling.md)）
4. SLP の手順（[第 16 章](16-tables-and-layout.md)）
5. VE の価値の式と、価値を上げる 4 つの型（[第 16 章](16-tables-and-layout.md)）
6. 設備総合効率の 3 つの掛け算（この章）

??? note "解答（到達チェック）"

    1. 方法研究は仕事のやり方を調べてむだを省くもので、工程分析、動作分析、運搬分析などがあります。作業測定は仕事の時間を測って基準を決めるもので、ストップウォッチ法、ワークサンプリング、PTS 法などがあります
    2. 最早結合点時刻を前から（入ってくる作業の「始まりの最早結合点時刻 + 所要時間」の最大）、最遅結合点時刻を後ろから（出ていく作業の「終わりの最遅結合点時刻 − 所要時間」の最小）求めます。全余裕（終わりの最遅 − 始まりの最早 − 所要時間）が 0 の作業をつないだ経路がクリティカルパスです
    3. 前の機械の時間が後の機械の時間以下の仕事を、前の機械の短い順に前へ並べ、残りの仕事を、後の機械の長い順に後ろへ並べます
    4. P-Q 分析 → 物の流れ分析 → アクティビティ相互関係分析 → 相互関係ダイアグラム → 面積の決定 → 配置案の作成と評価
    5. 価値 = 機能 ÷ コスト。機能を保ちコストを下げる、機能を上げコストを保つ、機能を上げコストを下げる、コストを少し上げ機能を大きく上げる
    6. 設備総合効率 = 時間稼働率 × 性能稼働率 × 良品率（= 価値稼働時間 ÷ 負荷時間）

## 17.7 振り返り

- 予想は当たりましたか。1 つ目の問いで、3 つの率のどれかを忘れませんでしたか。図の 4 本の棒と、3 つの率の対応を確かめてください
- 到達チェックで書けなかった項目はどれですか。第 4 部では、グラフ・並べ替え・表の集計という、Python の道具の違いで計画の問題を解きました。どの問題に、どの道具を使ったかを並べてください

## 17.8 まとめ

- 設備総合効率を 3 つの率の掛け算で求め、価値稼働時間 ÷ 負荷時間と一致することをテストで確かめた
- MTBF・MTTR・可用率と、故障強度率・故障度数率を、共通の割り算の関数にまとめて書いた
- 第 4 部の到達チェックで、日程・配置・設計・設備の計算を振り返った

第 5 部（第 18〜20 章）では、店舗の立地と法令の基準、配送のルート、売場の運営に進みます。
