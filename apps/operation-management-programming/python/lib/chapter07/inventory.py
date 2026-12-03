"""在庫の発注方式。経済的発注量、在庫費用、発注点、有効在庫、定期発注の発注量。"""

import math


def _check_non_negative(**values: int) -> None:
    """名前つきの値が、すべて 0 以上であることを確かめる。"""
    for name, value in values.items():
        if value < 0:
            raise ValueError(f"{name}は 0 以上でなければならない")


def eoq(annual_demand: int, order_cost: int, holding_cost: float) -> float:
    """経済的発注量 = √（2 × 年間の需要量 × 1 回の発注費 ÷ 1 個の年間の保管費）。"""
    _check_non_negative(需要量=annual_demand)
    if order_cost < 1:
        raise ValueError("発注費は 1 円以上でなければならない")
    if holding_cost <= 0:
        raise ValueError("保管費は 0 より大きくなければならない")
    return math.sqrt(2 * annual_demand * order_cost / holding_cost)


def total_inventory_cost(
    annual_demand: int, order_cost: int, holding_cost: float, order_quantity: float
) -> float:
    """年間の在庫費用 = 発注の回数 × 発注費 + 平均の在庫 × 保管費。"""
    if order_quantity < 1:
        raise ValueError("発注量は 1 以上でなければならない")
    ordering = annual_demand / order_quantity * order_cost
    holding = order_quantity / 2 * holding_cost
    return ordering + holding


def reorder_point(daily_demand: int, lead_time: int, safety_stock: int = 0) -> int:
    """発注点 = 1 日の需要量 × 調達期間 + 安全在庫。"""
    _check_non_negative(需要量=daily_demand, 調達期間=lead_time, 安全在庫=safety_stock)
    return daily_demand * lead_time + safety_stock


def available_inventory(on_hand: int, on_order: int, allocated: int) -> int:
    """有効在庫 = 手持ちの在庫 + 発注残 − 引当済（出荷が決まった分）。"""
    _check_non_negative(手持ち=on_hand, 発注残=on_order, 引当済=allocated)
    return on_hand + on_order - allocated


def periodic_order_quantity(
    daily_demand: int,
    review_period: int,
    lead_time: int,
    safety_stock: int,
    available: int,
) -> int:
    """定期発注の発注量 =（発注間隔 + 調達期間）の需要 + 安全在庫 − 有効在庫。

    有効在庫で足りるときは、発注しない（0）。
    """
    if review_period < 1:
        raise ValueError("発注間隔は 1 以上でなければならない")
    _check_non_negative(調達期間=lead_time)
    needed = reorder_point(daily_demand, review_period + lead_time, safety_stock)
    return max(needed - available, 0)
