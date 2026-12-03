import pandas as pd
import pytest

from lib.chapter11.pos import (
    abc_classify,
    item_sales,
    load_items,
    load_pos,
    pareto_table,
    pi_value,
)

SALES = pd.Series({"tea": 200, "milk": 500, "bread": 300})
POS = pd.DataFrame(
    {
        "receipt": ["R1", "R1", "R2", "R3", "R3"],
        "item": ["milk", "bread", "milk", "tea", "milk"],
        "quantity": [1, 2, 1, 3, 2],
        "amount": [200, 360, 200, 420, 400],
    }
)


def test_品目別の売上は金額を合計して多い順に並べる() -> None:
    sales = item_sales(POS)
    assert sales.to_dict() == {"milk": 800, "tea": 420, "bread": 360}
    assert sales.index.tolist() == ["milk", "tea", "bread"]


def test_パレート図の表は構成比と累積構成比を持つ() -> None:
    table = pareto_table(SALES)
    assert table.index.tolist() == ["milk", "bread", "tea"]
    assert table["share"].tolist() == pytest.approx([0.5, 0.3, 0.2])
    assert table["cumulative"].tolist() == pytest.approx([0.5, 0.8, 1.0])


def test_割り切れない構成比も合計は1になる() -> None:
    table = pareto_table(pd.Series({"a": 1, "b": 1, "c": 1}))
    assert table["share"].tolist() == pytest.approx([1 / 3] * 3)
    assert table["cumulative"].iloc[-1] == pytest.approx(1)


@pytest.mark.parametrize(
    "sales", [pd.Series(dtype=int), pd.Series({"a": 0}), pd.Series({"a": -1})]
)
def test_売上は0以上で合計が正でなければ並べない(sales: pd.Series) -> None:
    with pytest.raises(ValueError, match="売上"):
        pareto_table(sales)


def test_累積構成比が境界以下の品目をAとBに分ける() -> None:
    # 累積構成比が境界とちょうど同じ品目は、境界の内側に入れる
    table = abc_classify(SALES, a_limit=0.5, b_limit=0.8)
    assert table["rank"].to_dict() == {"milk": "A", "bread": "B", "tea": "C"}


@pytest.mark.parametrize(("a", "b"), [(0, 0.9), (0.7, 0.7), (0.9, 0.7), (0.7, 1)])
def test_境界は0より大きくAはBより小さく1未満(a: float, b: float) -> None:
    with pytest.raises(ValueError, match="境界"):
        abc_classify(SALES, a_limit=a, b_limit=b)


def test_PI値は客数1000人あたりの販売数量() -> None:
    # 客数（レシートの数）は 3。牛乳は 1 + 1 + 2 = 4 個なので、4 ÷ 3 × 1000
    pi = pi_value(POS)
    assert pi["milk"] == pytest.approx(4000 / 3)
    assert pi["tea"] == pytest.approx(1000)


def test_金額のPI値も求められる() -> None:
    pi = pi_value(POS, column="amount")
    assert pi["bread"] == pytest.approx(120_000)


def test_PI値は数量か金額で求める() -> None:
    with pytest.raises(ValueError, match="数量か金額"):
        pi_value(POS, column="receipt")


def test_店舗のPOSの明細を読み込む() -> None:
    pos = load_pos()
    assert pos.columns.tolist() == [
        "receipt",
        "date",
        "member",
        "item",
        "quantity",
        "amount",
    ]
    assert pos["receipt"].nunique() == 288
    assert pos["amount"].sum() == 149_910


def test_店舗の商品表を読み込む() -> None:
    items = load_items()
    assert list(items.loc["milk"]) == ["dairy", 200, 150]


def test_店舗の売上のABC分析() -> None:
    table = abc_classify(item_sales(load_pos()), a_limit=0.7, b_limit=0.9)
    assert table.index[table["rank"] == "A"].tolist() == [
        "milk",
        "bread",
        "tea",
        "coffee",
    ]
    assert table.index[table["rank"] == "C"].tolist() == ["apple", "cookie"]


def test_売上が0の品目があっても合計が正なら並べる() -> None:
    table = pareto_table(pd.Series({"a": 1, "b": 0}))
    assert table["cumulative"].tolist() == pytest.approx([1, 1])
