---
type: Article
title: "第 6 章: モジュールと MRP"
description: "部品表の展開と資材所要量計画（MRP）の一巡を、モジュール・例外・データクラスを使って作る。第 1 部の到達チェックつき。"
tags: [article,operation-management-programming,python]
status: draft
generated: { by: claude-code, at: 2026-12-02T00:00:00Z }
---

# 第 6 章: モジュールと MRP

## 6.1 この章の地図

第 1 部の締めくくりです。製品の需要から、部品をいつ、いくつ発注すればよいかを計算する **MRP**（資材所要量計画）を作ります。第 1 部で学んだ、リスト・辞書・関数・制御フローを総動員します。新しく使うのは、ファイルを分けて読み込む **モジュール**、値をひとまとめにする **データクラス**、自分で作る **例外** です。

```mermaid
flowchart LR
  A["製品の需要<br/>（基準生産計画）"] --> C["総所要量"]
  B["部品表<br/>BomLine"] --> C
  C --> D["正味所要量<br/>手持ちを引く"]
  D --> E["ロットまとめ<br/>計画受入"]
  E --> F["先行計算<br/>計画発注"]
  F -->|"親の発注 × 個数"| C
```

図の最後の矢印のとおり、親の品目の計画発注が、子の品目の総所要量になります。この繰り返しを、部品表の段ごとに進めます。

| 項目 | 内容 |
| :--- | :--- |
| 運営管理の題材 | MRP（総所要量・正味所要量・ロットまとめ・先行計算）、部品表のストラクチャ型とサマリー型、独立需要と従属需要。製番管理と追番管理、JIT とかんばん |
| 新しく使う Python | モジュールの読み込み、データクラス（`dataclass`） |
| あわせて出てくる | 例外クラス（自分で作る例外）、`try` と `except`、`enumerate`、辞書内包表記 |
| ファイル | 実装: `lib/chapter06/bom.py`、`lib/chapter06/mrp.py`／テスト: `test/chapter06/`（自分で書くときは `practice/chapter06/`） |
| 前提 | [第 1 章](01-preparation-and-first-test.md) 〜 [第 5 章](05-control-flow-and-line-balancing.md) |

### 式とコードの対応

| 運営管理の言葉 | コードの名前 |
| :--- | :--- |
| 部品表の 1 行（親・子・個数） | `BomLine` |
| 品目（リードタイム・ロット・手持ち） | `Item` |
| 1 つの品目の期ごとの計画 | `MrpRecord` の `gross`（総所要量）・`net`（正味所要量）・`receipts`（計画受入）・`releases`（計画発注） |
| サマリー型の部品表 | `summarize_bom` の戻り値 |
| 低位レベルコード | `low_level_codes` の戻り値 |
| MRP の一巡 | `mrp_record`（1 品目）、`plan`（全品目） |

## 6.2 予想する

例の製品は、架空の棚 X です。棚 X 1 個に、側板 A を 2 個、天板 B を 1 個、金具 C を 4 個使います。側板 A 1 個にも、金具 C を 2 個使います。紙で答えてから、先へ進みます。

1. 棚 X を 1 個作るのに、金具 C は全部でいくつ要りますか
2. 側板 A の総所要量が、1〜4 期で 0、20、40、0 個です。手持ちが 30 個あるとき、期ごとの正味所要量（足りない数）はいくつですか
3. 天板 B は 25 個単位で発注し、発注から受け入れまで 1 期かかります。2 期目に 5 個足りないとき、何個を、何期目に発注しますか

## 6.3 MRP の考え方

### 資材管理と MRP

製品を作るのに必要な資材（材料と部品）を、必要なときに、必要な数だけ用意する仕事を **資材管理** といいます。資材の種類を減らし、共通にする（**資材の標準化**）と、管理が楽になります。

製品の需要は、市場で決まります（**独立需要**）。部品の需要は、製品をいつ、いくつ作るかから、計算で決まります（**従属需要**）。従属需要を、部品表を使って計算する仕組みが **MRP**（Material Requirements Planning）です。出発点は、製品を期ごとにいくつ作るかを決めた **基準生産計画** です。MRP は、品目ごとに、次の 4 つの手順を進めます。

| 順 | 手順 | 内容 |
| :--- | :--- | :--- |
| 1 | 総所要量の計算 | 親の品目の計画発注 × 親 1 個当たりの個数を、期ごとに足す。製品は、需要そのもの |
| 2 | 正味所要量の計算 | 総所要量から、手持ちの在庫で足りる分を引く |
| 3 | ロットまとめ | 正味所要量を、発注の単位（ロット）の倍数に切り上げる（計画受入）。余った分は、次の期に使う |
| 4 | 先行計算 | 受け入れる期から、リードタイム（発注から受け入れまでの期の数）だけ前に、発注する（計画発注） |

### 部品表の 2 つの形

| 形 | 内容 | 例の棚 X |
| :--- | :--- | :--- |
| ストラクチャ型 | 親と子の 1 段ずつの関係を、行で並べる | X → A 2 個、X → B 1 個、X → C 4 個、A → C 2 個 |
| サマリー型 | 製品 1 個に要る品目ごとの合計だけを並べる | A 2 個、B 1 個、C 8 個 |

サマリー型は、全部でいくつ要るかがすぐ分かりますが、どの段で使うか（いつ要るか）の情報を持ちません。MRP の計算には、ストラクチャ型を使います。サマリー型からストラクチャ型には、戻せません。

### 低位レベルコード

金具 C は、棚 X の直下（1 段目）と、側板 A の下（2 段目）の両方に現れます。C の総所要量を計算するには、親の X と A の両方の計画発注が出ている必要があります。そこで、品目ごとに、**現れる最も深い段**（**低位レベルコード**）を求め、浅い段から順に計画します。C の低位レベルコードは 2 なので、A（1）の後に計画します。

### ほかの生産の管理の方式

注文ごとに製造番号を付けて部品をそろえる **製番管理** は、個別受注の生産に向きます。製品と部品に通し番号を付け、作った数の累計で進み具合を管理する方式を **追番管理** といいます。**JIT**（ジャストインタイム）は、必要なものを、必要なときに、必要な数だけ作る考え方で、後の工程が引き取った分を前の工程に知らせる札（**かんばん**）で生産を指示します。異常があれば機械が自分で止まる **自働化** と合わせて、トヨタ生産方式の柱です。MRP は、計画から前の工程に作らせる **プッシュ型**、かんばんは、後の工程が必要な分を引き取る **プル型** です。

## 6.4 プログラミング

### モジュール、データクラス、例外

**モジュール** は、Python のファイルのことです。別のファイルの関数やクラスは、`from ファイルの場所 import 名前` で読み込みます。ファイルの場所は、ディレクトリの区切りを `.` で書きます。これまでも、テストのファイルから、実装のファイルを読み込んできました。この章では、実装を `bom.py`（部品表）と `mrp.py`（計画）の 2 つのモジュールに分け、`mrp.py` から `bom.py` を読み込みます。

**データクラス** は、いくつかの値を、名前を付けてひとまとめにする型です。`class` の前に `@dataclass(frozen=True)` を付け、値の名前と型を並べます（次の節の `BomLine` が例です）。

- `BomLine("X", "A", 2)` のように、書いた順の引数で作り、`line.quantity` のように、名前で値を取り出します
- 中身が同じなら、`==` で等しくなります
- `frozen=True` を付けると、作った後で値を書き換えられません。部品表の 1 行が、計算の途中で変わってしまうことを防ぎます

**例外** は、エラーを知らせる仕組みです。`class MrpError(ValueError):` と書くと、これまで使ってきた `ValueError` の一種として、この章のための例外 `MrpError` を作れます。中身は、説明の文だけでかまいません。出された例外は、`try:` の中で起きたものを `except MrpError as error:` で受け止めて、処理を続けられます（ノートブックで使います）。

### Red と Green: 部品表の 1 行

`practice/chapter06/` を作り（`mkdir practice/chapter06`）、`practice/chapter06/test_bom.py` にテストを書きます。おかしな行（個数が 0 以下、親と子が同じ）を作れないことも、先に決めます。

<!-- replay: imports practice/chapter06/test_bom.py -->
```python
import pytest

from practice.chapter06.bom import BomLine
```

<!-- replay: add practice/chapter06/test_bom.py -->
```python
def test_部品表の1行は親と子と個数() -> None:
    line = BomLine("X", "A", 2)
    assert (line.parent, line.child, line.quantity) == ("X", "A", 2)
    assert line == BomLine("X", "A", 2)


def test_部品表の行は書き換えられない() -> None:
    line = BomLine("X", "A", 2)
    with pytest.raises(AttributeError):
        line.quantity = 3  # type: ignore[misc]


@pytest.mark.parametrize("quantity", [0, -1])
def test_個数は1以上(quantity: int) -> None:
    with pytest.raises(ValueError, match="個数は 1 以上"):
        BomLine("X", "A", quantity)


def test_親と子が同じ行は作れない() -> None:
    with pytest.raises(ValueError, match="親と子が同じ"):
        BomLine("X", "X", 1)
```

書き換えられないときの `FrozenInstanceError` は、`AttributeError` の一種です。行末の `# type: ignore[misc]` は、書き換えられない値への代入を、型の検査（mypy）が誤りと知らせるのを、この行に限って止める印です。

<!-- replay: run -->
```text
ModuleNotFoundError: No module named 'practice.chapter06.bom'
```

`practice/chapter06/bom.py` に書きます。データクラスでは、値を受け取った直後に呼ばれる `__post_init__` に、確かめる処理を書きます。`self` は、作っている途中の、その行そのものです。

<!-- replay: set practice/chapter06/bom.py -->
```python
from dataclasses import dataclass


@dataclass(frozen=True)
class BomLine:
    """部品表の 1 行。親の品目 1 個に、子の品目が quantity 個要る。"""

    parent: str
    child: str
    quantity: int

    def __post_init__(self) -> None:
        if self.quantity < 1:
            raise ValueError("個数は 1 以上でなければならない")
        if self.parent == self.child:
            raise ValueError("親と子が同じ行は作れない")
```

<!-- replay: run -->
```text
5 passed
```

### サマリー型と低位レベルコード

ストラクチャ型の部品表（`BomLine` のリスト）から、サマリー型と、品目ごとの低位レベルコードを求めます。棚 X の部品表を、テストの定数にします。

<!-- replay: imports practice/chapter06/test_bom.py -->
```python
import pytest

from practice.chapter06.bom import BomLine, MrpError, low_level_codes, summarize_bom

SHELF = [
    BomLine("X", "A", 2),
    BomLine("X", "B", 1),
    BomLine("X", "C", 4),
    BomLine("A", "C", 2),
]
```

<!-- replay: add practice/chapter06/test_bom.py -->
```python
def test_サマリー型は製品1個に要る品目ごとの合計() -> None:
    assert summarize_bom(SHELF, "X") == {"A": 2, "B": 1, "C": 8}


def test_途中の品目から展開できる() -> None:
    assert summarize_bom(SHELF, "A") == {"C": 2}


def test_子のない品目のサマリーは空() -> None:
    assert summarize_bom(SHELF, "C") == {}


def test_3段の部品表を展開する() -> None:
    bom = [BomLine("X", "A", 2), BomLine("A", "D", 3), BomLine("D", "E", 5)]
    assert summarize_bom(bom, "X") == {"A": 2, "D": 6, "E": 30}


def test_低位レベルコードは品目が現れる最も深い段() -> None:
    assert low_level_codes(SHELF, "X") == {"X": 0, "A": 1, "B": 1, "C": 2}


def test_部品表が輪になっていたら展開できない() -> None:
    bom = [BomLine("X", "A", 1), BomLine("A", "B", 1), BomLine("B", "A", 1)]
    with pytest.raises(MrpError, match="輪"):
        summarize_bom(bom, "X")
    with pytest.raises(MrpError, match="輪"):
        low_level_codes(bom, "X")


def test_MrpErrorはValueErrorの一種() -> None:
    assert issubclass(MrpError, ValueError)
```

<!-- replay: run -->
```text
ImportError: cannot import name 'MrpError'
```

どちらも、段ごとに繰り返して求めます（関数が自分自身を呼ぶ書き方もありますが、この連載では使いません）。部品表が、A の子が B、B の子が A のように輪になっていると、繰り返しが終わりません。輪がなければ、子のある段の数は、部品表の行の数を超えません。そこで、繰り返しの回数に上限を置き、上限に達したら `MrpError` を出します。`bom.py` の先頭を、次のようにします。

<!-- replay: imports practice/chapter06/bom.py -->
```python
from dataclasses import dataclass


class MrpError(ValueError):
    """部品表や資材所要量の計画が、計算できない。"""
```

末尾に、2 つの関数を足します。

<!-- replay: add practice/chapter06/bom.py -->
```python
def summarize_bom(bom: list[BomLine], product: str) -> dict[str, int]:
    """ストラクチャ型の部品表から、製品 1 個に要る品目ごとの個数（サマリー型）を返す。

    段ごとに展開する。輪がなければ、子のある段の数は、部品表の行の数を超えない。
    """
    totals: dict[str, int] = {}
    level = {product: 1}
    for _ in range(len(bom) + 2):
        if not level:
            return totals
        next_level: dict[str, int] = {}
        for line in bom:
            if line.parent in level:
                count = level[line.parent] * line.quantity
                next_level[line.child] = next_level.get(line.child, 0) + count
                totals[line.child] = totals.get(line.child, 0) + count
        level = next_level
    raise MrpError("部品表が輪になっている")


def low_level_codes(bom: list[BomLine], product: str) -> dict[str, int]:
    """品目ごとの低位レベルコード（その品目が現れる最も深い段。製品は 0）を返す。"""
    codes = {product: 0}
    for _ in range(len(bom) + 2):
        changed = False
        for line in bom:
            if line.parent in codes and codes.get(line.child, -1) <= codes[line.parent]:
                codes[line.child] = codes[line.parent] + 1
                changed = True
        if not changed:
            return codes
    raise MrpError("部品表が輪になっている")
```

- `range(n)` は、0 から n − 1 までの整数の並びです。`for _ in range(n):` で、n 回繰り返します。使わない値の名前は `_` にします
- `summarize_bom` の `level` は、今の段の品目と、製品 1 個当たりの個数です。金具 C は、1 段目で 4 個、2 段目で 2 × 2 = 4 個が足されて、8 個になります
- `low_level_codes` は、親のコードより深くない子を見つけたら、親のコード + 1 に直すことを、直すものがなくなるまで繰り返します。まだコードのない子は、`get` の既定値 −1 で、必ず直す対象になります

<!-- replay: run -->
```text
12 passed
```

### 品目のデータクラス

計画は、別のモジュール `practice/chapter06/mrp.py` に書きます。品目の情報（リードタイム・ロット・手持ち）を、データクラスにします。ロットと手持ちには、既定値を付けます。`practice/chapter06/test_mrp.py` にテストを書きます。

<!-- replay: imports practice/chapter06/test_mrp.py -->
```python
import pytest

from practice.chapter06.mrp import Item
```

<!-- replay: add practice/chapter06/test_mrp.py -->
```python
def test_品目の既定値はロット1と手持ち0() -> None:
    item = Item("X", lead_time=1)
    assert (item.lot_size, item.on_hand) == (1, 0)


@pytest.mark.parametrize(
    ("lead_time", "lot_size", "on_hand", "message"),
    [(-1, 1, 0, "リードタイム"), (1, 0, 0, "ロット"), (1, 1, -1, "手持ち")],
)
def test_品目の値の範囲(
    lead_time: int, lot_size: int, on_hand: int, message: str
) -> None:
    with pytest.raises(ValueError, match=message):
        Item("X", lead_time=lead_time, lot_size=lot_size, on_hand=on_hand)
```

<!-- replay: run -->
```text
ModuleNotFoundError: No module named 'practice.chapter06.mrp'
```

<!-- replay: set practice/chapter06/mrp.py -->
```python
from dataclasses import dataclass


@dataclass(frozen=True)
class Item:
    """品目。リードタイムは期の数、ロットは発注の単位、手持ちは最初の期の前の在庫。"""

    name: str
    lead_time: int
    lot_size: int = 1
    on_hand: int = 0

    def __post_init__(self) -> None:
        if self.lead_time < 0:
            raise ValueError("リードタイムは 0 以上でなければならない")
        if self.lot_size < 1:
            raise ValueError("ロットは 1 以上でなければならない")
        if self.on_hand < 0:
            raise ValueError("手持ちは 0 以上でなければならない")
```

<!-- replay: run -->
```text
16 passed
```

### 1 つの品目の計画

総所要量のリストと品目から、6.3 の手順 2〜4 を進めます。`import` に、`bom.py` の `MrpError` を足します。別のモジュールの名前も、同じ書き方で読み込めます。

<!-- replay: imports practice/chapter06/test_mrp.py -->
```python
import pytest

from practice.chapter06.bom import MrpError
from practice.chapter06.mrp import Item, MrpRecord, mrp_record
```

<!-- replay: add practice/chapter06/test_mrp.py -->
```python
def test_正味所要量は手持ちで足りない分() -> None:
    record = mrp_record([0, 20, 40, 0], Item("A", lead_time=1, on_hand=30))
    assert record.net == [0, 0, 30, 0]
    assert record.receipts == [0, 0, 30, 0]


def test_ロットまとめで余った分は次の期に使う() -> None:
    record = mrp_record([0, 10, 20, 0], Item("B", lead_time=1, lot_size=25, on_hand=5))
    assert record.net == [0, 5, 0, 0]
    assert record.receipts == [0, 25, 0, 0]


def test_ロットの倍数に切り上げる() -> None:
    record = mrp_record([0, 101, 0, 0], Item("C", lead_time=0, lot_size=50))
    assert record.receipts == [0, 150, 0, 0]
    record = mrp_record([0, 100, 0, 0], Item("C", lead_time=0, lot_size=50))
    assert record.receipts == [0, 100, 0, 0]


def test_先行計算でリードタイムだけ前に発注する() -> None:
    record = mrp_record([0, 0, 10, 20], Item("X", lead_time=2))
    assert record.releases == [10, 20, 0, 0]


def test_リードタイム0なら受け入れる期に発注する() -> None:
    record = mrp_record([0, 0, 10, 20], Item("X", lead_time=0))
    assert record.releases == [0, 0, 10, 20]


def test_計画の期間より前に発注が要るなら計算できない() -> None:
    with pytest.raises(MrpError, match="X の発注が、計画の最初の期より前"):
        mrp_record([0, 10, 0, 0], Item("X", lead_time=2))


def test_記録は総所要量も持つ() -> None:
    record = mrp_record([5], Item("X", lead_time=0, on_hand=5))
    assert record == MrpRecord(gross=[5], net=[0], receipts=[0], releases=[0])
```

2 つ目のテストでは、2 期目に 5 個足りないので 25 個を受け入れ、余った 20 個で 3 期目の 20 個をまかないます。3 期目の正味所要量は 0 です。

<!-- replay: run -->
```text
ImportError: cannot import name 'MrpRecord'
```

`mrp.py` の先頭の `import` を、次のようにします。

<!-- replay: imports practice/chapter06/mrp.py -->
```python
from dataclasses import dataclass

from practice.chapter06.bom import MrpError
```

末尾に、記録のデータクラスと関数を足します。

<!-- replay: add practice/chapter06/mrp.py -->
```python
@dataclass(frozen=True)
class MrpRecord:
    """1 つの品目の、期ごとの計画。"""

    gross: list[int]
    net: list[int]
    receipts: list[int]
    releases: list[int]


def mrp_record(gross: list[int], item: Item) -> MrpRecord:
    """総所要量から、正味所要量・計画受入（ロットまとめ）・計画発注（先行計算）を求める。"""
    inventory = item.on_hand
    net = []
    receipts = []
    for required in gross:
        shortage = max(required - inventory, 0)
        lots, remainder = divmod(shortage, item.lot_size)
        if remainder > 0:
            lots += 1
        receipt = lots * item.lot_size
        inventory += receipt - required
        net.append(shortage)
        receipts.append(receipt)
    if sum(receipts[: item.lead_time]) > 0:
        raise MrpError(f"{item.name} の発注が、計画の最初の期より前に要る")
    releases = receipts[item.lead_time :] + [0] * item.lead_time
    return MrpRecord(gross, net, receipts, releases)
```

- `inventory` は、その期の初めの在庫です。足りない分（正味所要量）を、ロットの倍数に切り上げて受け入れ（第 2 章の `divmod` と同じ切り上げ）、その期に使った分を引きます
- 先行計算は、リストのずらしです。`receipts[item.lead_time :]` はリードタイムの分だけ先頭を除いたリスト、`[0] * item.lead_time` は 0 をその数だけ並べたリストで、`+` でつなぐと、全体が前にずれます
- ずらして先頭から消える受け入れがあれば、その発注は計画の最初の期より前に要ります。黙って捨てずに、`MrpError` にします

<!-- replay: run -->
```text
23 passed
```

### 全品目を計画する

最後に、6.1 の図の矢印（親の計画発注 → 子の総所要量）をつなぎます。品目の情報を、テストの定数に足します。

<!-- replay: imports practice/chapter06/test_mrp.py -->
```python
import pytest

from practice.chapter06.bom import BomLine, MrpError
from practice.chapter06.mrp import Item, MrpRecord, mrp_record, plan

SHELF = [
    BomLine("X", "A", 2),
    BomLine("X", "B", 1),
    BomLine("X", "C", 4),
    BomLine("A", "C", 2),
]
ITEMS = {
    "X": Item("X", lead_time=1),
    "A": Item("A", lead_time=1, on_hand=30),
    "B": Item("B", lead_time=1, lot_size=25, on_hand=5),
    "C": Item("C", lead_time=1, lot_size=100, on_hand=50),
}
```

<!-- replay: add practice/chapter06/test_mrp.py -->
```python
def test_親の発注から子の総所要量を求めて全品目を計画する() -> None:
    records = plan(ITEMS, SHELF, "X", [0, 0, 10, 20])
    assert records["X"].releases == [0, 10, 20, 0]
    assert records["A"].gross == [0, 20, 40, 0]
    assert records["B"].releases == [25, 0, 0, 0]
    assert records["C"].gross == [0, 100, 80, 0]
    assert records["C"].releases == [100, 100, 0, 0]


def test_計画は低位レベルコードの浅い順に並ぶ() -> None:
    records = plan(ITEMS, SHELF, "X", [0, 0, 10, 20])
    assert list(records) == ["X", "A", "B", "C"]


def test_品目の情報がなければ計画できない() -> None:
    items = {"X": ITEMS["X"], "A": ITEMS["A"], "B": ITEMS["B"]}
    with pytest.raises(MrpError, match="品目 C の情報がない"):
        plan(items, SHELF, "X", [0, 0, 10, 20])
```

金具 C の総所要量は、2 期目が X の発注 10 × 4 = 40 と、A の発注 30 × 2 = 60 の合計 100、3 期目が X の発注 20 × 4 = 80 です。C を A より先に計画すると、A の分の 60 が抜けて、1 つ目のテストが落ちます。

<!-- replay: run -->
```text
ImportError: cannot import name 'plan'
```

`mrp.py` の `import` に、部品表の名前を足します。

<!-- replay: imports practice/chapter06/mrp.py -->
```python
from dataclasses import dataclass

from practice.chapter06.bom import BomLine, MrpError, low_level_codes
```

<!-- replay: add practice/chapter06/mrp.py -->
```python
def plan(
    items: dict[str, Item], bom: list[BomLine], product: str, demand: list[int]
) -> dict[str, MrpRecord]:
    """製品の期ごとの需要から、部品表のすべての品目の計画を返す。

    低位レベルコードの浅い順に計画し、親の計画発注 × 個数を、子の総所要量に足す。
    """
    codes = low_level_codes(bom, product)
    gross = {name: [0] * len(demand) for name in codes}
    gross[product] = list(demand)
    records: dict[str, MrpRecord] = {}
    for level in range(max(codes.values()) + 1):
        for name, code in codes.items():
            if code != level:
                continue
            if name not in items:
                raise MrpError(f"品目 {name} の情報がない")
            records[name] = mrp_record(gross[name], items[name])
            _add_to_children(gross, bom, name, records[name].releases)
    return records


def _add_to_children(
    gross: dict[str, list[int]], bom: list[BomLine], parent: str, releases: list[int]
) -> None:
    """親の計画発注 × 個数を、子の総所要量に足す。"""
    for line in bom:
        if line.parent == parent:
            for period, release in enumerate(releases):
                gross[line.child][period] += release * line.quantity
```

- `{name: [0] * len(demand) for name in codes}` は、品目ごとに 0 を並べたリストを持つ辞書を作ります（**辞書内包表記**）。製品だけ、需要で置き換えます
- `enumerate(releases)` は、`(番号, 値)` の組を、0 番から順に取り出します。番号が、期を表します
- `list(demand)` は、需要のリストの写しを作ります。写しにしないと、計画の中で渡された需要のリストを書き換えるおそれがあります

<!-- replay: run -->
```text
26 passed
```

### Refactor

`bom.py` は部品表だけ、`mrp.py` は計画だけを受け持つので、部品表の形を変えても、計画のコードは読み込む名前が変わらなければ直さずに済みます。完成形は `lib/chapter06/` で、`mrp.py` は `lib.chapter06.bom` から読み込みます。完成形のテストは、書き換えられないこと、1 個でも先に要ること、行の順の 3 件を足しています。

```bash
uv run pytest test/chapter06
```

```text
29 passed
```

### 予想の答え合わせ

次の内容を `practice/chapter06/answer.py` に保存して、`uv run python -m practice.chapter06.answer` で実行します。

```python
from lib.chapter06.bom import BomLine, summarize_bom
from lib.chapter06.mrp import Item, mrp_record

shelf = [
    BomLine("X", "A", 2),
    BomLine("X", "B", 1),
    BomLine("X", "C", 4),
    BomLine("A", "C", 2),
]
print(summarize_bom(shelf, "X")["C"])
print(mrp_record([0, 20, 40, 0], Item("A", lead_time=1, on_hand=30)).net)
b = mrp_record([0, 5, 0, 0], Item("B", lead_time=1, lot_size=25))
print(b.receipts, b.releases)
```

```text
8
[0, 0, 30, 0]
[0, 25, 0, 0] [25, 0, 0, 0]
```

- 1 つ目の問い: 棚 X の直下に 4 個、側板 A 2 個の下に 2 × 2 = 4 個で、合計 8 個です
- 2 つ目の問い: 2 期目の 20 個は手持ちでまかない、残りは 10 個です。3 期目の 40 個には 30 個足りません。正味所要量は 0、0、30、0 です
- 3 つ目の問い: 25 個単位に切り上げて 25 個を、1 期前の 1 期目に発注します

### ノートブックで試す

`notebooks/ch06_modules_and_mrp.ipynb` を開き（起動は `uv run jupyter lab --notebook-dir notebooks`）、Run All Cells で実行します。この章のノートブックには、スライダーはありません。「Parameters」のセルの需要や、金具 C のロットを書き換えて、もう一度、上から実行します。計画できないときは、`try` と `except` で受け止めて、理由を表示します。

## 6.5 規則で言うと

1. **役割ごとにモジュールを分ける。** 部品表と計画を、別のファイルにする
2. **ひとまとまりの値は、データクラスにする。** 作るときに確かめて、作った後は書き換えない
3. **計算できない状況は、専用の例外で知らせる。** 黙って値を捨てない

| 混同しやすい点 | 違い（コードで言うと） |
| :--- | :--- |
| 総所要量と正味所要量 | 正味所要量は `max(required - inventory, 0)` で、手持ちを引いた後の足りない数です |
| 正味所要量と計画受入 | 計画受入は、正味所要量を `item.lot_size` の倍数に切り上げた数です |
| 計画受入と計画発注 | 計画発注は、計画受入を `item.lead_time` の期だけ前にずらしたリストです |
| ストラクチャ型とサマリー型 | ストラクチャ型は `BomLine` のリスト、サマリー型は `summarize_bom` が返す、品目 → 個数の辞書です |
| 独立需要と従属需要 | 製品の需要は `plan` の引数 `demand` で外から与え、部品の需要は `_add_to_children` で計算します |
| プッシュ型とプル型 | MRP は計画から発注を出す（この章）。かんばんは、後の工程が使った分だけを補充します |

**このモデルが成り立たない場面**: この章の MRP は、リードタイムが一定で、発注した数がそのとおりに届き、不良も出ないと仮定しています。実際には、遅れや不良に備えて、余分な在庫（安全在庫。第 8 章）や、余分な期間を見込みます。また、工場の能力（作れる量の上限）を考えていないので、計画どおりに作れるかは、別に確かめます（第 15 章の工数計画）。

## 6.6 練習問題

| 種類 | 問題 |
| :--- | :--- |
| 想起 | 本文を閉じて、MRP の 4 つの手順を、順に書いてください |
| 生成 | 親の計画発注のリストと個数から、子の総所要量のリストを返す関数 `child_gross(releases, quantity)` を、テストから書いてください |
| 多様 | 側板 A（リードタイム 1 期、手持ち 30 個）の総所要量が、1〜4 期で 0、0、60、0 個のとき、計画発注はどうなりますか。手で計算してから確かめてください |
| 交互 | 第 2 章の復習です。棚 X の原価が 7,000 円のとき、売価値入率 30% の売価はいくらですか |

??? note "解答（先に自分で取り組んでから、開いてください）"

    **想起**: 総所要量の計算 → 正味所要量の計算 → ロットまとめ → 先行計算 です。6.3 の表と見比べます。

    **生成**: テストと実装の例です。

    ```python
    def child_gross(releases: list[int], quantity: int) -> list[int]:
        return [release * quantity for release in releases]


    def test_子の総所要量は親の発注に個数を掛けたもの() -> None:
        assert child_gross([0, 10, 20, 0], 4) == [0, 40, 80, 0]
    ```

    **多様**: 3 期目の 60 個のうち、手持ちで 30 個をまかない、足りない 30 個を、1 期前の 2 期目に発注します。

    ```python
    def test_多様の解答() -> None:
        record = mrp_record([0, 0, 60, 0], Item("A", lead_time=1, on_hand=30))
        assert record.releases == [0, 30, 0, 0]
    ```

    **交互**: 7,000 × 100 ÷ 70 = 10,000 円です。

    ```python
    def test_交互の解答() -> None:
        assert price_from_cost(7_000, 30) == 10_000
    ```

### 到達チェック

第 1 部の終わりです。ノートを閉じて、白紙に書き出してください。書けなかった項目は、該当する章に戻ります。

1. 生産性・歩留り・稼働率の式（[第 1 章](01-preparation-and-first-test.md)）
2. 売価値入率と原価値入率の式と、売価値入率から売価を決める式（[第 2 章](02-data-types-and-markup.md)）
3. JAN コードのチェックデジットの計算の手順（[第 3 章](03-containers-and-jan-code.md)）
4. 標準時間の、外掛け法と内掛け法の式（[第 4 章](04-functions-and-standard-time.md)）
5. 編成効率とバランスロス率の式（[第 5 章](05-control-flow-and-line-balancing.md)）
6. MRP の 4 つの手順の順（この章）

??? note "解答（到達チェック）"

    1. 生産性 = 産出量 ÷ 投入量、歩留り = 製品の量 ÷ 投入した主原材料の量、稼働率 = 稼働した時間 ÷ 利用できる時間
    2. 売価値入率 = (売価 − 原価) ÷ 売価、原価値入率 = (売価 − 原価) ÷ 原価、売価 = 原価 ÷ (1 − 売価値入率)
    3. 右端から 3・1・3・1… の重みを掛けて足し、和を 10 の倍数に切り上げるのに足りない数
    4. 外掛け法 = 正味時間 × (1 + 余裕率)、内掛け法 = 正味時間 ÷ (1 − 余裕率)
    5. 編成効率 = 作業時間の合計 ÷ (工程の数 × サイクルタイム)、バランスロス率 = 1 − 編成効率
    6. 総所要量の計算 → 正味所要量の計算 → ロットまとめ → 先行計算

## 6.7 振り返り

- 予想は当たりましたか。1 つ目の問いで 4 個や 6 個と答えた人は、どの段を見落としましたか
- 第 1 部で、一番つまずいた所はどこでしたか

## 6.8 まとめ

- 部品表の行と品目を、データクラスにして、おかしな値を作れないようにした
- 部品表と計画をモジュールに分け、MRP の 4 つの手順を、低位レベルコードの順に全品目へ進めた
- 計算できない状況（部品表の輪、計画の期間より前の発注）を、専用の例外で知らせた

第 1 部はここまでです。第 2 部の第 7 章では、図の描き方を学び、経済的発注量と発注方式を分析します。
