import pytest

from lib.chapter08.simulation import (
    InventoryLog,
    generate_demands,
    simulate_fixed_interval,
    simulate_fixed_quantity,
)


def test_同じ種なら同じ需要の並びになる() -> None:
    assert generate_demands(20, 5, 10, seed=1) == generate_demands(20, 5, 10, seed=1)


def test_種が違えば需要の並びも違う() -> None:
    assert generate_demands(20, 5, 10, seed=1) != generate_demands(20, 5, 10, seed=2)


def test_需要は日数分の0以上の整数() -> None:
    demands = generate_demands(2, 5, 200, seed=1)
    assert len(demands) == 200
    assert all(isinstance(d, int) and d >= 0 for d in demands)
    assert 0 in demands


def test_ばらつきがなければ需要は毎日平均() -> None:
    assert generate_demands(20, 0, 3, seed=1) == [20, 20, 20]


def test_需要の平均はおよそ指定の平均() -> None:
    demands = generate_demands(20, 5, 1000, seed=1)
    assert sum(demands) / len(demands) == pytest.approx(20, abs=0.5)


@pytest.mark.parametrize(
    ("mean", "std", "days"), [(-1, 5, 10), (20, -1, 10), (20, 5, -1)]
)
def test_需要の値は0以上(mean: int, std: float, days: int) -> None:
    with pytest.raises(ValueError, match="0 以上"):
        generate_demands(mean, std, days, seed=1)


def test_定量発注は有効在庫が発注点以下になった日に発注する() -> None:
    log = simulate_fixed_quantity(
        [10, 10, 10, 10, 10],
        lead_time=2,
        initial=30,
        reorder_point=15,
        order_quantity=40,
    )
    # 2 日目の終わりに 10 個 → 発注し、4 日目の初めに 40 個が入る
    assert log == InventoryLog(stock=[20, 10, 0, 30, 20], shortage=0, orders=1)


def test_発注残があれば有効在庫が発注点を超えて重ねて発注しない() -> None:
    log = simulate_fixed_quantity(
        [10] * 6, lead_time=3, initial=30, reorder_point=25, order_quantity=40
    )
    assert log.orders == 2


def test_在庫が足りない分は売り逃しとして数える() -> None:
    log = simulate_fixed_quantity(
        [10, 10, 10], lead_time=2, initial=15, reorder_point=0, order_quantity=40
    )
    assert log == InventoryLog(stock=[5, 0, 0], shortage=15, orders=1)


def test_定期発注は発注間隔ごとに目標の在庫まで発注する() -> None:
    log = simulate_fixed_interval(
        [10, 10, 10, 10, 10], lead_time=1, initial=30, review_period=2, target=40
    )
    # 1・3・5 日目の終わりに、有効在庫 20 個を目標の 40 個まで埋める（20 個ずつ）
    assert log == InventoryLog(stock=[20, 30, 20, 30, 20], shortage=0, orders=3)


def test_目標に届いていれば定期発注でも発注しない() -> None:
    log = simulate_fixed_interval(
        [0, 0, 0], lead_time=1, initial=50, review_period=1, target=40
    )
    assert log == InventoryLog(stock=[50, 50, 50], shortage=0, orders=0)


@pytest.mark.parametrize(("lead_time", "initial"), [(0, 30), (2, -1)])
def test_調達期間は1以上で最初の在庫は0以上(lead_time: int, initial: int) -> None:
    with pytest.raises(ValueError):
        simulate_fixed_quantity([10], lead_time, initial, 15, 40)


def test_発注間隔は1以上() -> None:
    with pytest.raises(ValueError, match="発注間隔は 1 以上"):
        simulate_fixed_interval([10], 1, 30, review_period=0, target=40)


def test_平均や日数が0でも需要を作れる() -> None:
    assert generate_demands(0, 0, 3, seed=1) == [0, 0, 0]
    assert generate_demands(20, 5, 0, seed=1) == []


def test_最初の在庫が0でも動かせる() -> None:
    log = simulate_fixed_quantity(
        [5], lead_time=1, initial=0, reorder_point=0, order_quantity=1
    )
    assert log == InventoryLog(stock=[0], shortage=5, orders=1)


def test_結果は書き換えられない() -> None:
    log = simulate_fixed_quantity([5], 1, 10, 0, 10)
    with pytest.raises(AttributeError):
        log.orders = 0  # type: ignore[misc]
