"""架空の店舗のデータ（data/store_*.csv）の形と、表どうしの整合のテスト。"""

import csv
import math
from collections import defaultdict
from pathlib import Path

DATA = Path(__file__).resolve().parents[2] / "data"


def _rows(name: str) -> list[dict[str, str]]:
    with open(DATA / name, encoding="utf-8", newline="") as file:
        return list(csv.DictReader(file))


def _items() -> dict[str, dict[str, str]]:
    return {row["item"]: row for row in _rows("store_items.csv")}


def test_商品は5部門に2品目ずつで原価は売価より安い() -> None:
    items = _items()
    assert len(items) == 10
    departments = defaultdict(list)
    for name, row in items.items():
        departments[row["department"]].append(name)
        assert 0 < int(row["cost"]) < int(row["price"])
    assert sorted(len(names) for names in departments.values()) == [2] * 5


def test_明細の金額は売価と数量の積() -> None:
    items = _items()
    for row in _rows("store_pos.csv"):
        price = int(items[row["item"]]["price"])
        assert int(row["amount"]) == price * int(row["quantity"]) > 0


def test_明細は2025年11月の1か月で会員IDは架空の連番か空() -> None:
    for row in _rows("store_pos.csv"):
        assert row["date"].startswith("2025-11-")
        member = row["member"]
        assert member == "" or (member[0] == "M" and member[1:].isdigit())


def test_同じレシートの明細は同じ日と同じ会員() -> None:
    seen: dict[str, tuple[str, str]] = {}
    for row in _rows("store_pos.csv"):
        key = (row["date"], row["member"])
        assert seen.setdefault(row["receipt"], key) == key


def test_部門別の売上と粗利益は明細の合計と一致する() -> None:
    items = _items()
    sales: dict[str, int] = defaultdict(int)
    profit: dict[str, int] = defaultdict(int)
    for row in _rows("store_pos.csv"):
        item = items[row["item"]]
        sales[item["department"]] += int(row["amount"])
        profit[item["department"]] += int(row["amount"]) - int(item["cost"]) * int(
            row["quantity"]
        )
    for row in _rows("store_departments.csv"):
        assert int(row["sales"]) == sales[row["department"]]
        assert int(row["gross_profit"]) == profit[row["department"]]


def test_在庫高の原価と売価の比は部門の原価率と矛盾しない() -> None:
    for row in _rows("store_departments.csv"):
        cost_ratio = 1 - int(row["gross_profit"]) / int(row["sales"])
        stock_ratio = int(row["inventory_cost"]) / int(row["inventory_retail"])
        assert math.isclose(stock_ratio, cost_ratio, abs_tol=0.001)
