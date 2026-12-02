"""値入率（売価基準と原価基準）と、売価の決め方。"""


def markup_on_price(price: int, cost: int) -> float:
    """売価値入率 = (売価 − 原価) ÷ 売価 を返す。0.25 は 25%。"""
    if price <= 0:
        raise ValueError("売価は 1 円以上でなければならない")
    return (price - cost) / price


def markup_on_cost(price: int, cost: int) -> float:
    """原価値入率 = (売価 − 原価) ÷ 原価 を返す。"""
    if cost <= 0:
        raise ValueError("原価は 1 円以上でなければならない")
    return (price - cost) / cost


def price_from_cost(cost: int, markup_percent: int) -> int:
    """原価と売価値入率（パーセント）から売価を返す。1 円未満は切り上げる。

    小数の割り算は誤差が出るので、整数のまま計算する。
    """
    if not 0 <= markup_percent < 100:
        raise ValueError("値入率は 0 以上 100 未満のパーセントで指定する")
    price, remainder = divmod(cost * 100, 100 - markup_percent)
    if remainder > 0:
        price += 1
    return price


def to_markup_on_cost(on_price: float) -> float:
    """売価値入率を、原価値入率に換算する。"""
    if on_price >= 1:
        raise ValueError("売価値入率は 1 未満でなければならない")
    return on_price / (1 - on_price)


def to_markup_on_price(on_cost: float) -> float:
    """原価値入率を、売価値入率に換算する。"""
    if on_cost <= -1:
        raise ValueError("原価値入率は -1 より大きくなければならない")
    return on_cost / (1 + on_cost)
