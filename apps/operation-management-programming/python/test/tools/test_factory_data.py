"""架空の工場のデータ（data/factory_*.csv）の形と値の範囲のテスト。"""

import csv
from pathlib import Path

DATA = Path(__file__).resolve().parents[2] / "data"


def _rows(name: str) -> list[dict[str, str]]:
    with open(DATA / name, encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def test_需要は24か月分が月の順に抜けなく並ぶ() -> None:
    months = [row["month"] for row in _rows("factory_demand.csv")]
    expected = [f"{2024 + i // 12}-{i % 12 + 1:02d}" for i in range(24)]
    assert months == expected


def test_需要は製品ごとに0以上の整数() -> None:
    for row in _rows("factory_demand.csv"):
        assert list(row) == ["month", "A", "B", "C"]
        for product in "ABC":
            assert row[product].isdigit()


def test_検査は20群で1群5個の測定値() -> None:
    rows = _rows("factory_inspection.csv")
    assert [int(row["subgroup"]) for row in rows] == list(range(1, 21))
    for row in rows:
        values = [float(row[f"x{i}"]) for i in range(1, 6)]
        assert all(49 < v < 51 for v in values)
