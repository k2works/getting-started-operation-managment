import pandas as pd
import pytest

from lib.chapter11.pos import load_pos
from lib.chapter12.basket import association_rules, basket_metrics, basket_table

POS = pd.DataFrame(
    {
        "receipt": ["R1", "R1", "R2", "R3", "R3", "R3", "R4"],
        "item": ["milk", "bread", "milk", "bread", "milk", "tea", "tea"],
    }
)


def test_レシートごとに買った品目の表を作る() -> None:
    baskets = basket_table(POS)
    assert baskets.index.tolist() == ["R1", "R2", "R3", "R4"]
    assert baskets.loc["R1"].to_dict() == {"bread": True, "milk": True, "tea": False}
    assert baskets.loc["R4"].to_dict() == {"bread": False, "milk": False, "tea": True}


def test_同じ品目を2行買っても1回と数える() -> None:
    twice = pd.DataFrame({"receipt": ["R1", "R1"], "item": ["milk", "milk"]})
    assert basket_table(twice).loc["R1", "milk"]


def test_支持度と信頼度とリフト値() -> None:
    # 4 枚のうち、牛乳は 3 枚、パンは 2 枚、両方は 2 枚
    metrics = basket_metrics(basket_table(POS), "milk", "bread")
    assert metrics["support"] == pytest.approx(2 / 4)
    assert metrics["confidence"] == pytest.approx(2 / 3)
    assert metrics["lift"] == pytest.approx((2 / 3) / (2 / 4))


def test_向きを逆にすると信頼度は変わりリフト値は変わらない() -> None:
    baskets = basket_table(POS)
    forward = basket_metrics(baskets, "milk", "bread")
    backward = basket_metrics(baskets, "bread", "milk")
    assert backward["support"] == pytest.approx(forward["support"])
    assert backward["confidence"] == pytest.approx(1)
    assert backward["lift"] == pytest.approx(forward["lift"])


def test_リフト値が1なら偶然と同じ_1未満なら一緒に買われにくい() -> None:
    baskets = basket_table(POS)
    assert basket_metrics(baskets, "bread", "tea")["lift"] == pytest.approx(1)
    assert basket_metrics(baskets, "milk", "tea")["lift"] == pytest.approx(2 / 3)


@pytest.mark.parametrize(("x", "y"), [("milk", "milk"), ("milk", "coffee")])
def test_品目は表にある違う2品目にする(x: str, y: str) -> None:
    with pytest.raises(ValueError, match="品目"):
        basket_metrics(basket_table(POS), x, y)


def test_最小支持度以上の組を_リフト値の高い順に並べる() -> None:
    rules = association_rules(basket_table(POS), min_support=0.25)
    assert rules.columns.tolist() == ["x", "y", "support", "confidence", "lift"]
    assert rules["lift"].tolist() == pytest.approx([4 / 3, 4 / 3, 1, 1, 2 / 3, 2 / 3])


def test_最小支持度とちょうど同じ組は残す() -> None:
    rules = association_rules(basket_table(POS), min_support=0.5)
    pairs = set(zip(rules["x"], rules["y"], strict=True))
    assert pairs == {("milk", "bread"), ("bread", "milk")}


@pytest.mark.parametrize("min_support", [0, 1.1])
def test_最小支持度は0より大きく1以下(min_support: float) -> None:
    with pytest.raises(ValueError, match="最小支持度"):
        association_rules(basket_table(POS), min_support)


def test_品目が1つしかなければ組はない() -> None:
    only_milk = pd.DataFrame({"receipt": ["R1"], "item": ["milk"]})
    assert association_rules(basket_table(only_milk), min_support=0.1).empty


def test_店舗のパンと牛乳は一緒に買われやすい() -> None:
    baskets = basket_table(load_pos())
    assert len(baskets) == 288
    metrics = basket_metrics(baskets, "bread", "milk")
    assert metrics["support"] == pytest.approx(66 / 288)
    assert metrics["confidence"] == pytest.approx(66 / 93)
    assert metrics["lift"] == pytest.approx(1.492, abs=1e-3)


def test_店舗でリフト値がいちばん高いのはコーヒーとドーナツ() -> None:
    rules = association_rules(basket_table(load_pos()), min_support=0.1)
    assert set(rules.iloc[0][["x", "y"]]) == {"coffee", "donut"}
    assert rules.iloc[0]["lift"] == pytest.approx(3.023, abs=1e-3)


def test_最小支持度は1ちょうどにできる() -> None:
    rules = association_rules(basket_table(POS), min_support=1)
    assert rules.empty
