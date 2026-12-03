import pytest

from lib.chapter06.bom import BomLine, MrpError
from lib.chapter06.mrp import Item, MrpRecord, mrp_record, plan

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


def test_品目と記録は書き換えられない() -> None:
    item = Item("X", lead_time=1)
    record = mrp_record([0], item)
    with pytest.raises(AttributeError):
        item.on_hand = 1  # type: ignore[misc]
    with pytest.raises(AttributeError):
        record.net = []  # type: ignore[misc]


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


def test_最初の期より前に1個でも要るなら計算できない() -> None:
    with pytest.raises(MrpError, match="計画の最初の期より前"):
        mrp_record([1, 0], Item("X", lead_time=1))


def test_記録は総所要量も持つ() -> None:
    record = mrp_record([5], Item("X", lead_time=0, on_hand=5))
    assert record == MrpRecord(gross=[5], net=[0], receipts=[0], releases=[0])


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
