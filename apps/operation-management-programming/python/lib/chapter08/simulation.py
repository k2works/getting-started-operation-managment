"""在庫のシミュレーション。乱数で需要を作り、定量発注と定期発注で在庫を動かす。"""

import random
from collections.abc import Callable
from dataclasses import dataclass


@dataclass(frozen=True)
class InventoryLog:
    """シミュレーションの結果。日ごとの終わりの在庫、売り逃した数、発注の回数。"""

    stock: list[int]
    shortage: int
    orders: int


def generate_demands(mean: int, std: float, days: int, seed: int) -> list[int]:
    """1 日の需要を、正規分布の乱数で days 日分作る。負の値は 0 にする。

    同じ seed なら、同じ並びになる。
    """
    if mean < 0 or std < 0 or days < 0:
        raise ValueError("平均・標準偏差・日数は 0 以上でなければならない")
    generator = random.Random(seed)
    return [max(round(generator.gauss(mean, std)), 0) for _ in range(days)]


def _simulate(
    demands: list[int],
    lead_time: int,
    initial: int,
    order_rule: Callable[[int, int], int],
) -> InventoryLog:
    """1 日ずつ、入荷 → 販売 → 発注 の順に進める。

    order_rule は（日、有効在庫）から発注量を返す関数。発注は lead_time 日後の
    初めに入荷する。在庫が足りない分は、売り逃しとして数える。
    """
    if lead_time < 1:
        raise ValueError("調達期間は 1 以上でなければならない")
    if initial < 0:
        raise ValueError("最初の在庫は 0 以上でなければならない")
    arrivals = [0] * (len(demands) + lead_time)
    stock, on_order, shortage, orders = initial, 0, 0, 0
    log = []
    for day, demand in enumerate(demands):
        stock += arrivals[day]
        on_order -= arrivals[day]
        sold = min(stock, demand)
        shortage += demand - sold
        stock -= sold
        quantity = order_rule(day, stock + on_order)
        if quantity > 0:
            arrivals[day + lead_time] += quantity
            on_order += quantity
            orders += 1
        log.append(stock)
    return InventoryLog(log, shortage, orders)


def simulate_fixed_quantity(
    demands: list[int],
    lead_time: int,
    initial: int,
    reorder_point: int,
    order_quantity: int,
) -> InventoryLog:
    """定量発注方式。有効在庫が発注点以下になった日に、決まった量を発注する。"""

    def rule(day: int, available: int) -> int:
        return order_quantity if available <= reorder_point else 0

    return _simulate(demands, lead_time, initial, rule)


def simulate_fixed_interval(
    demands: list[int],
    lead_time: int,
    initial: int,
    review_period: int,
    target: int,
) -> InventoryLog:
    """定期発注方式。発注間隔ごとに、有効在庫を目標の量まで埋める分を発注する。"""
    if review_period < 1:
        raise ValueError("発注間隔は 1 以上でなければならない")

    def rule(day: int, available: int) -> int:
        if day % review_period != 0:
            return 0
        return max(target - available, 0)

    return _simulate(demands, lead_time, initial, rule)
