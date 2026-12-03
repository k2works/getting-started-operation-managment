"""X̄-R 管理図。群ごとの平均と範囲から、中心線と管理限界線を求める。"""

import csv
import math
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path

import numpy as np

INSPECTION_PATH = (
    Path(__file__).resolve().parents[2] / "data" / "factory_inspection.csv"
)

# 群の大きさ -> (A2, D3, D4)。品質管理の教科書の係数表の値。
# D3 は、群の大きさが 6 以下では 0（下方管理限界を考えない）
CONTROL_CHART_FACTORS: dict[int, tuple[float, float, float]] = {
    2: (1.880, 0, 3.267),
    3: (1.023, 0, 2.574),
    4: (0.729, 0, 2.282),
    5: (0.577, 0, 2.114),
    6: (0.483, 0, 2.004),
    7: (0.419, 0.076, 1.924),
    8: (0.373, 0.136, 1.864),
    9: (0.337, 0.184, 1.816),
    10: (0.308, 0.223, 1.777),
}


@dataclass(frozen=True)
class ControlLimits:
    """管理図の 3 本の線。下方管理限界、中心線、上方管理限界。"""

    lower: float
    center: float
    upper: float


def load_inspection() -> np.ndarray:
    """架空の工場の、部品の長さの測定値（mm）。行が群（1 日）、列が 1 個ずつの値。"""
    with open(INSPECTION_PATH, encoding="utf-8", newline="") as file:
        rows = list(csv.DictReader(file))
    return np.array([[float(row[f"x{i}"]) for i in range(1, 6)] for row in rows])


def xbar_r_limits(
    subgroups: Sequence[Sequence[float]],
) -> tuple[ControlLimits, ControlLimits]:
    """X̄ 管理図と R 管理図の線を、群の平均と範囲から求める。

    X̄ 管理図: 中心線 ± A2 × 範囲の平均。R 管理図: D3・D4 × 範囲の平均。
    """
    if len({len(group) for group in subgroups}) != 1:
        raise ValueError("測定値は、群を行にした表で渡さなければならない")
    data = np.asarray(subgroups, dtype=float)
    if data.shape[1] not in CONTROL_CHART_FACTORS:
        raise ValueError("群の大きさは 2 以上 10 以下でなければならない")
    a2, d3, d4 = CONTROL_CHART_FACTORS[data.shape[1]]
    grand_mean = float(data.mean(axis=1).mean())
    mean_range = float(np.ptp(data, axis=1).mean())
    xbar = ControlLimits(
        grand_mean - a2 * mean_range, grand_mean, grand_mean + a2 * mean_range
    )
    return xbar, ControlLimits(d3 * mean_range, mean_range, d4 * mean_range)


def out_of_control(values: list[float], limits: ControlLimits) -> list[int]:
    """管理限界線の外に出た点の番号（1 から数える）。線の上の点は外としない。"""
    return [
        number
        for number, value in enumerate(values, start=1)
        if _beyond(value, limits.upper, 1) or _beyond(value, limits.lower, -1)
    ]


def _beyond(value: float, limit: float, direction: int) -> bool:
    """value が limit を direction の向き（1 は上、-1 は下）に越えたか。

    小数の誤差で線をわずかに越えただけなら、線の上とみなす。
    """
    return (value - limit) * direction > 0 and not math.isclose(value, limit)
