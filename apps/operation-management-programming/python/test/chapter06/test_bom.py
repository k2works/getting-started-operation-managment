import pytest

from lib.chapter06.bom import BomLine, MrpError, low_level_codes, summarize_bom

SHELF = [
    BomLine("X", "A", 2),
    BomLine("X", "B", 1),
    BomLine("X", "C", 4),
    BomLine("A", "C", 2),
]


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


def test_行の順に関係なく低位レベルコードを求める() -> None:
    bom = [BomLine("D", "E", 1), BomLine("A", "D", 1), BomLine("X", "A", 1)]
    assert low_level_codes(bom, "X") == {"X": 0, "A": 1, "D": 2, "E": 3}


def test_部品表が輪になっていたら展開できない() -> None:
    bom = [BomLine("X", "A", 1), BomLine("A", "B", 1), BomLine("B", "A", 1)]
    with pytest.raises(MrpError, match="輪"):
        summarize_bom(bom, "X")
    with pytest.raises(MrpError, match="輪"):
        low_level_codes(bom, "X")


def test_MrpErrorはValueErrorの一種() -> None:
    assert issubclass(MrpError, ValueError)
