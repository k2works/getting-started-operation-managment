"""標準時間（レイティングと、外掛け法・内掛け法の余裕率）。時間の単位は秒など、そろえて使う。"""


def normal_time(observed: float, rating_percent: int = 100) -> float:
    """正味時間 = 観測時間 × レイティング係数 ÷ 100 を返す。標準の速さが 100。"""
    if observed < 0:
        raise ValueError("観測時間は 0 以上でなければならない")
    if rating_percent <= 0:
        raise ValueError("レイティング係数は 0 より大きくなければならない")
    return observed * rating_percent / 100


def standard_time_external(normal: float, allowance_rate: float) -> float:
    """外掛け法: 標準時間 = 正味時間 × (1 + 余裕率)。余裕率 = 余裕時間 ÷ 正味時間。"""
    if allowance_rate < 0:
        raise ValueError("余裕率は 0 以上でなければならない")
    return normal * (1 + allowance_rate)


def standard_time_internal(normal: float, allowance_rate: float) -> float:
    """内掛け法: 標準時間 = 正味時間 ÷ (1 − 余裕率)。余裕率 = 余裕時間 ÷ 標準時間。"""
    if not 0 <= allowance_rate < 1:
        raise ValueError("余裕率は 0 以上 1 未満でなければならない")
    return normal / (1 - allowance_rate)


def standard_time(
    observed: float,
    rating_percent: int = 100,
    allowance_rate: float = 0.0,
    *,
    method: str = "external",
) -> float:
    """観測時間から、正味時間を経て、標準時間を返す。method は external か internal。"""
    normal = normal_time(observed, rating_percent)
    if method == "external":
        return standard_time_external(normal, allowance_rate)
    if method == "internal":
        return standard_time_internal(normal, allowance_rate)
    raise ValueError("method は external か internal で指定する")
