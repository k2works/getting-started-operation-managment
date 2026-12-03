"""安全在庫。需要のばらつきに備える在庫を、サービス率から決める。"""

import math
from statistics import NormalDist


def safety_factor(service_level: float) -> float:
    """安全係数。需要が正規分布に従うとき、品切れしない確率がサービス率になる値。"""
    if not 0.5 <= service_level < 1:
        raise ValueError("サービス率は 0.5 以上 1 未満でなければならない")
    return NormalDist().inv_cdf(service_level)


def safety_stock(service_level: float, demand_std: float, lead_time: int) -> int:
    """安全在庫 = 安全係数 × 1 日の需要の標準偏差 × √調達期間（切り上げ）。"""
    if demand_std < 0 or lead_time < 0:
        raise ValueError("標準偏差と調達期間は 0 以上でなければならない")
    factor = safety_factor(service_level)
    return math.ceil(factor * demand_std * math.sqrt(lead_time))
