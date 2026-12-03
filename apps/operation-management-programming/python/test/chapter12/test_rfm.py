import pandas as pd
import pytest

from lib.chapter11.pos import load_pos
from lib.chapter12.rfm import rfm_scores, rfm_table

POS = pd.DataFrame(
    {
        "receipt": ["R1", "R1", "R2", "R3", "R4"],
        "date": ["2025-11-01", "2025-11-01", "2025-11-10", "2025-11-20", "2025-11-25"],
        "member": pd.array(["M1", "M1", "M2", "M1", None], dtype="string"),
        "amount": [200, 180, 300, 400, 280],
    }
)
TABLE = pd.DataFrame(
    {
        "recency": [1, 30, 5, 12, 2, 20],
        "frequency": [9, 1, 4, 2, 6, 3],
        "monetary": [5000, 200, 1500, 900, 3000, 700],
    },
    index=["A", "B", "C", "D", "E", "F"],
)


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


def test_店舗の会員のRFM() -> None:
    table = rfm_table(load_pos(), today="2025-12-01")
    assert len(table) == 30
    assert table.loc["M006"].to_dict() == {
        "recency": 1,
        "frequency": 20,
        "monetary": 9850,
    }
    scores = rfm_scores(table, levels=3)
    best = scores[(scores["R"] == 3) & (scores["F"] == 3) & (scores["M"] == 3)]
    assert best.index.tolist() == ["M003", "M006", "M009", "M011", "M020"]


def test_明細の最後の日を基準日にできる() -> None:
    table = rfm_table(POS, today="2025-11-25")
    assert table.loc["M1", "recency"] == 5
