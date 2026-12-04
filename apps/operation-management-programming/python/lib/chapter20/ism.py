"""ISM（インストアマーチャンダイジング）。客単価の 6 つの要素と、要素ごとの感度。"""

from dataclasses import dataclass, fields, replace

RATES = ("stop_rate", "view_rate", "purchase_rate")


@dataclass(frozen=True)
class BasketFactors:
    """客単価の 6 つの要素。"""

    path_length: float  # 動線長（通る売場の数）
    stop_rate: float  # 立寄率
    view_rate: float  # 視認率
    purchase_rate: float  # 買上率
    items: float  # 買上個数
    unit_price: float  # 商品単価

    def __post_init__(self) -> None:
        for field in fields(self):
            value = getattr(self, field.name)
            upper = 1 if field.name in RATES else float("inf")
            if not 0 <= value <= upper:
                raise ValueError(
                    f"{field.name} は 0 以上 {upper} 以下でなければならない"
                )


def basket_value(factors: BasketFactors) -> float:
    """客単価 = 動線長 × 立寄率 × 視認率 × 買上率 × 買上個数 × 商品単価。"""
    return (
        factors.path_length
        * factors.stop_rate
        * factors.view_rate
        * factors.purchase_rate
        * factors.items
        * factors.unit_price
    )


def sensitivity(factors: BasketFactors, name: str, delta: float) -> float:
    """要素 name を delta だけ上げたときに、客単価がいくら増えるか。"""
    if name not in {field.name for field in fields(factors)}:
        raise ValueError(f"{name} は客単価の要素ではない")
    raised = replace(factors, **{name: getattr(factors, name) + delta})
    return basket_value(raised) - basket_value(factors)
