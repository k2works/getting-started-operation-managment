"""陳列。高さによる陳列の範囲と、売上の比によるフェイスの配分。

範囲の高さは、出典によって幅があるので、この記事の仮定として引数にする。
"""

import math
from collections.abc import Mapping


def display_zone(
    height: float,
    effective: tuple[float, float] = (60, 170),
    golden: tuple[float, float] = (75, 135),
) -> str:
    """床からの高さ（cm）が、ゴールデンゾーン・有効陳列範囲・範囲外のどれか。"""
    if not effective[0] <= golden[0] <= golden[1] <= effective[1]:
        raise ValueError("ゴールデンゾーンは、有効陳列範囲の中になければならない")
    if golden[0] <= height <= golden[1]:
        return "ゴールデンゾーン"
    if effective[0] <= height <= effective[1]:
        return "有効陳列範囲"
    return "範囲外"


def allocate_facings(
    sales: Mapping[str, float], total: int, minimum: int = 1
) -> dict[str, int]:
    """棚の total フェイスを、どの商品にも minimum ずつ配り、残りを売上の比で配る。

    比の端数は切り捨て、余ったフェイスを、端数の大きい商品から 1 つずつ足す。
    """
    if not sales or any(v < 0 for v in sales.values()) or sum(sales.values()) <= 0:
        raise ValueError("フェイスを配る商品があり、売上は 0 以上で合計が正")
    rest = total - minimum * len(sales)
    if rest < 0:
        raise ValueError("フェイスの数が、最低の数 × 商品の数に足りない")
    quotas = {item: rest * value / sum(sales.values()) for item, value in sales.items()}
    facings = {item: minimum + math.floor(quota) for item, quota in quotas.items()}
    left = total - sum(facings.values())
    by_fraction = sorted(
        quotas, key=lambda item: quotas[item] - math.floor(quotas[item]), reverse=True
    )
    for item in by_fraction[:left]:
        facings[item] += 1
    return facings
