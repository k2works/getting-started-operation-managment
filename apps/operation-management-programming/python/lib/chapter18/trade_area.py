"""商圏。ライリーの法則、コンバースの商圏分岐点、格子の上の商圏の割合。"""

import math

import numpy as np


def _check_positive(*values: float) -> None:
    if any(value <= 0 for value in values):
        raise ValueError("人口と距離は正でなければならない")


def reilly_ratio(
    pop_a: float, pop_b: float, distance_a: float, distance_b: float
) -> float:
    """ライリーの法則。中間の町から A と B が引き付ける買い物の量の比 Ba ÷ Bb。

    Ba ÷ Bb = (A の人口 ÷ B の人口) × (B までの距離 ÷ A までの距離) の 2 乗。
    """
    _check_positive(pop_a, pop_b, distance_a, distance_b)
    return (pop_a / pop_b) * (distance_b / distance_a) ** 2


def breaking_point(pop_a: float, pop_b: float, distance: float) -> float:
    """コンバースの商圏分岐点。A から分岐点までの距離。

    A から = 都市の間の距離 ÷ (1 + √(B の人口 ÷ A の人口))。
    """
    _check_positive(pop_a, pop_b, distance)
    return distance / (1 + math.sqrt(pop_b / pop_a))


def reilly_share_grid(
    pop_a: float,
    pop_b: float,
    city_a: tuple[float, float],
    city_b: tuple[float, float],
    xs: np.ndarray,
    ys: np.ndarray,
) -> np.ndarray:
    """格子の点ごとに、買い物が A へ向かう割合 Ba ÷ (Ba + Bb)。

    行が縦の座標 ys、列が横の座標 xs の 2 次元の配列を返す。
    """
    _check_positive(pop_a, pop_b)
    if city_a == city_b:
        raise ValueError("2 つの都市は別の場所になければならない")
    x, y = np.meshgrid(xs, ys)
    distance_a = np.hypot(x - city_a[0], y - city_a[1])
    distance_b = np.hypot(x - city_b[0], y - city_b[1])
    # B の位置では distance_b が 0 になり、割合は 1 ÷ 無限大 = 0 になる
    with np.errstate(divide="ignore"):
        share: np.ndarray = 1 / (1 + (pop_b / pop_a) * (distance_a / distance_b) ** 2)
    return share
