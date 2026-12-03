import pytest

from lib.chapter08.safety_stock import safety_factor, safety_stock


def test_サービス率95パーセントの安全係数は約1_645() -> None:
    assert safety_factor(0.95) == pytest.approx(1.645, abs=1e-3)


def test_サービス率を上げると安全係数は大きくなる() -> None:
    assert safety_factor(0.99) == pytest.approx(2.326, abs=1e-3)


def test_サービス率50パーセントの安全係数は0() -> None:
    assert safety_factor(0.5) == 0


@pytest.mark.parametrize("level", [0.49, 1.0, 0.0])
def test_サービス率は0_5以上1未満(level: float) -> None:
    with pytest.raises(ValueError, match="0.5 以上 1 未満"):
        safety_factor(level)


def test_安全在庫は安全係数と標準偏差と調達期間の平方根の積を切り上げる() -> None:
    # 1.645 × 5 × √4 = 16.45 → 17
    assert safety_stock(0.95, 5, 4) == 17


def test_調達期間が4倍になると安全在庫はほぼ2倍() -> None:
    # 1.645 × 5 × √16 = 32.9 → 33
    assert safety_stock(0.95, 5, 16) == 33


def test_ばらつきがなければ安全在庫は0() -> None:
    assert safety_stock(0.95, 0, 4) == 0
    assert safety_stock(0.95, 5, 0) == 0


@pytest.mark.parametrize(("std", "lead_time"), [(-1, 4), (5, -1)])
def test_標準偏差と調達期間は0以上(std: float, lead_time: int) -> None:
    with pytest.raises(ValueError, match="0 以上"):
        safety_stock(0.95, std, lead_time)
