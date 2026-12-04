"""物流の指標。トラックの実車率・実働率・積載率と、DC と TC の比較。"""


def _ratio(part: float, whole: float) -> float:
    if whole <= 0 or not 0 <= part <= whole:
        raise ValueError("全体は正、部分は 0 以上で全体以下でなければならない")
    return part / whole


def loaded_ratio(loaded_km: float, total_km: float) -> float:
    """実車率 = 荷物を積んで走った距離 ÷ 走った距離の合計。"""
    return _ratio(loaded_km, total_km)


def working_ratio(working_days: float, available_days: float) -> float:
    """実働率 = 動いた日数 ÷ 使える日数（実在の日数）。"""
    return _ratio(working_days, available_days)


def load_factor(cargo: float, capacity: float) -> float:
    """積載率 = 積んだ量 ÷ 積める量。"""
    return _ratio(cargo, capacity)


def dc_tc_tradeoff(
    daily_volume: int,
    holding_days: int,
    holding_cost: float,
    supplier_days: int,
    delivery_days: int,
) -> dict[str, tuple[float, int]]:
    """DC と TC の、1 日の在庫の保管費と、注文から店に届くまでの日数。

    DC は holding_days 日分の在庫を持ち、センターから届けるだけで済む。
    TC は在庫を持たず、仕入先から届いた物を仕分けて店へ送る。
    """
    values = (daily_volume, holding_days, holding_cost, supplier_days, delivery_days)
    if any(value < 0 for value in values):
        raise ValueError("量・日数・費用は 0 以上でなければならない")
    dc_cost = daily_volume * holding_days * holding_cost
    return {
        "DC": (dc_cost, delivery_days),
        "TC": (0, supplier_days + delivery_days),
    }
