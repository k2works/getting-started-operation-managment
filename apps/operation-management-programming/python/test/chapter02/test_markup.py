import pytest

from lib.chapter02.markup import (
    markup_on_cost,
    markup_on_price,
    price_from_cost,
    to_markup_on_cost,
    to_markup_on_price,
)


def test_売価値入率は値入額を売価で割った値() -> None:
    assert markup_on_price(price=800, cost=600) == 0.25


def test_原価値入率は値入額を原価で割った値() -> None:
    assert markup_on_cost(price=800, cost=600) == pytest.approx(1 / 3)


def test_原価と売価が同じなら値入率は0() -> None:
    assert markup_on_price(price=500, cost=500) == 0
    assert markup_on_cost(price=500, cost=500) == 0


def test_原価割れの値入率はマイナスになる() -> None:
    assert markup_on_price(price=400, cost=500) == -0.25
    assert markup_on_cost(price=400, cost=500) == -0.2


def test_売価が1円でも売価値入率を計算できる() -> None:
    assert markup_on_price(price=1, cost=0) == 1


def test_原価が1円でも原価値入率を計算できる() -> None:
    assert markup_on_cost(price=2, cost=1) == 1


@pytest.mark.parametrize("price", [0, -1])
def test_売価が0以下なら売価値入率は計算できない(price: int) -> None:
    with pytest.raises(ValueError, match="売価は 1 円以上"):
        markup_on_price(price=price, cost=100)


@pytest.mark.parametrize("cost", [0, -1])
def test_原価が0以下なら原価値入率は計算できない(cost: int) -> None:
    with pytest.raises(ValueError, match="原価は 1 円以上"):
        markup_on_cost(price=100, cost=cost)


def test_売価値入率から売価を決める() -> None:
    assert price_from_cost(cost=600, markup_percent=25) == 800


def test_小数の誤差で1円ずれない() -> None:
    assert price_from_cost(cost=700, markup_percent=30) == 1000


def test_売価の1円未満は切り上げる() -> None:
    assert price_from_cost(cost=1000, markup_percent=40) == 1667
    assert price_from_cost(cost=1, markup_percent=1) == 2


@pytest.mark.parametrize("percent", [0, 99])
def test_値入率は0から99パーセントを受け付ける(percent: int) -> None:
    assert price_from_cost(cost=100, markup_percent=percent) == 100 * 100 // (
        100 - percent
    )


@pytest.mark.parametrize("percent", [-1, 100])
def test_範囲の外の値入率は受け付けない(percent: int) -> None:
    with pytest.raises(ValueError, match="値入率"):
        price_from_cost(cost=100, markup_percent=percent)


def test_売価値入率を原価値入率に換算する() -> None:
    assert to_markup_on_cost(0.25) == pytest.approx(1 / 3)
    assert to_markup_on_cost(0) == 0


def test_原価値入率を売価値入率に換算する() -> None:
    assert to_markup_on_price(1 / 3) == pytest.approx(0.25)
    assert to_markup_on_price(1) == 0.5


def test_換算して戻すと元の値になる() -> None:
    assert to_markup_on_price(to_markup_on_cost(0.4)) == pytest.approx(0.4)


def test_売価値入率が1以上なら換算できない() -> None:
    with pytest.raises(ValueError, match="1 未満"):
        to_markup_on_cost(1)


def test_原価値入率がマイナス1以下なら換算できない() -> None:
    with pytest.raises(ValueError, match="-1 より大きく"):
        to_markup_on_price(-1)
