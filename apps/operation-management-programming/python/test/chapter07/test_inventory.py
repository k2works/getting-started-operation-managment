import pytest

from lib.chapter07.inventory import (
    available_inventory,
    eoq,
    periodic_order_quantity,
    reorder_point,
    total_inventory_cost,
)


def test_経済的発注量は2DSをHで割った平方根() -> None:
    assert eoq(1200, 2000, 120) == pytest.approx(200)


def test_割り切れない経済的発注量は小数になる() -> None:
    assert eoq(1000, 2000, 120) == pytest.approx(182.574, abs=1e-3)


def test_発注費が4倍になると経済的発注量は2倍() -> None:
    assert eoq(1200, 8000, 120) == pytest.approx(2 * eoq(1200, 2000, 120))


def test_需要が0なら経済的発注量は0() -> None:
    assert eoq(0, 2000, 120) == 0


@pytest.mark.parametrize(
    ("demand", "order_cost", "holding_cost", "message"),
    [
        (-1, 2000, 120, "需要量は 0 以上"),
        (1200, 0, 120, "発注費は 1 円以上"),
        (1200, 2000, 0, "保管費は 0 より大きく"),
    ],
)
def test_経済的発注量の値の範囲(
    demand: int, order_cost: int, holding_cost: float, message: str
) -> None:
    with pytest.raises(ValueError, match=message):
        eoq(demand, order_cost, holding_cost)


def test_在庫費用は発注費と保管費の和() -> None:
    # 発注 6 回 × 2,000 円 + 平均在庫 100 個 × 120 円
    assert total_inventory_cost(1200, 2000, 120, 200) == pytest.approx(24_000)


def test_経済的発注量より多くても少なくても在庫費用は増える() -> None:
    best = total_inventory_cost(1200, 2000, 120, 200)
    assert total_inventory_cost(1200, 2000, 120, 150) > best
    assert total_inventory_cost(1200, 2000, 120, 250) > best


def test_発注量が1でも在庫費用を計算できる() -> None:
    assert total_inventory_cost(1200, 2000, 120, 1) == pytest.approx(2_400_060)


@pytest.mark.parametrize("quantity", [0, -1])
def test_発注量は1以上(quantity: int) -> None:
    with pytest.raises(ValueError, match="発注量は 1 以上"):
        total_inventory_cost(1200, 2000, 120, quantity)


def test_発注点は調達期間の需要と安全在庫の和() -> None:
    assert reorder_point(5, 6, 10) == 40


def test_安全在庫の既定値は0() -> None:
    assert reorder_point(5, 6) == 30


def test_調達期間が0なら発注点は安全在庫() -> None:
    assert reorder_point(5, 0, 10) == 10


@pytest.mark.parametrize(
    ("daily", "lead_time", "safety"), [(-1, 6, 10), (5, -1, 10), (5, 6, -1)]
)
def test_発注点の値は0以上(daily: int, lead_time: int, safety: int) -> None:
    with pytest.raises(ValueError, match="0 以上"):
        reorder_point(daily, lead_time, safety)


def test_有効在庫は手持ちと発注残から引当済を引く() -> None:
    assert available_inventory(on_hand=30, on_order=50, allocated=20) == 60


def test_引当が多ければ有効在庫は負になる() -> None:
    assert available_inventory(on_hand=10, on_order=0, allocated=25) == -15


@pytest.mark.parametrize(
    ("on_hand", "on_order", "allocated"), [(-1, 0, 0), (0, -1, 0), (0, 0, -1)]
)
def test_有効在庫の値は0以上(on_hand: int, on_order: int, allocated: int) -> None:
    with pytest.raises(ValueError, match="0 以上"):
        available_inventory(on_hand, on_order, allocated)


def test_定期発注の発注量は次の入荷までの需要と安全在庫から有効在庫を引く() -> None:
    # (発注間隔 7 日 + 調達期間 3 日) × 5 個 + 安全在庫 10 個 − 有効在庫 25 個
    assert periodic_order_quantity(5, 7, 3, 10, 25) == 35


def test_有効在庫が足りていれば定期発注の発注量は0() -> None:
    assert periodic_order_quantity(5, 7, 3, 10, 60) == 0
    assert periodic_order_quantity(5, 7, 3, 10, 70) == 0


def test_有効在庫が負なら定期発注で埋める() -> None:
    assert periodic_order_quantity(5, 7, 3, 10, -15) == 75


@pytest.mark.parametrize(
    ("daily", "period", "lead_time", "safety"),
    [(-1, 7, 3, 10), (5, 0, 3, 10), (5, 7, -1, 10), (5, 7, 3, -1)],
)
def test_定期発注の値の範囲(
    daily: int, period: int, lead_time: int, safety: int
) -> None:
    with pytest.raises(ValueError):
        periodic_order_quantity(daily, period, lead_time, safety, 0)


def test_発注費が1円でも経済的発注量を計算できる() -> None:
    assert eoq(1200, 1, 120) == pytest.approx(4.472, abs=1e-3)


def test_保管費が1円未満でも経済的発注量を計算できる() -> None:
    assert eoq(1200, 2000, 0.5) == pytest.approx(3098.387, abs=1e-3)


def test_小さい値でも割り算を切り捨てない() -> None:
    assert eoq(1, 1, 3) == pytest.approx(0.8165, abs=1e-4)


def test_発注間隔は1日でもよい() -> None:
    assert periodic_order_quantity(5, 1, 3, 10, 25) == 5
