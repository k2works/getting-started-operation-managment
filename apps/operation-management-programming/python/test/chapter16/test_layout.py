import pandas as pd
import pytest

from lib.chapter16.layout import di_analysis, from_to_chart, pq_classify, reverse_flow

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


def test_境界の値() -> None:
    with pytest.raises(ValueError, match="境界"):
        pq_classify(VOLUMES, 0.8, 0.8)
    with pytest.raises(ValueError, match="生産量"):
        pq_classify(pd.Series({"P1": 0}), 0.8, 0.95)
    table = pq_classify(pd.Series({"P1": 1, "P2": 0}), 0.8, 0.95)
    assert table["layout"].tolist() == ["機能別", "機能別"]
