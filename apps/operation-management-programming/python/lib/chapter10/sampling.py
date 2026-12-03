"""抜取検査。二項分布で、ロットが合格する確率（OC 曲線）と、2 つの危険を求める。"""

import numpy as np
from scipy.stats import binom


def acceptance_probability(
    sample_size: int, acceptance_number: int, defect_rate: float
) -> float:
    """不良率 defect_rate のロットから sample_size 個を抜き取り、不良が
    acceptance_number 個以下でロットが合格する確率（二項分布の累積確率）。
    """
    if not 0 <= acceptance_number <= sample_size or sample_size < 1:
        raise ValueError("抜取数は 1 以上、合格判定個数は 0 以上抜取数以下にする")
    if not 0 <= defect_rate <= 1:
        raise ValueError("不良率は 0 以上 1 以下でなければならない")
    return float(binom.cdf(acceptance_number, sample_size, defect_rate))


def oc_curve(
    sample_size: int, acceptance_number: int, defect_rates: list[float]
) -> np.ndarray:
    """OC 曲線。不良率ごとの、ロットが合格する確率。"""
    return np.array(
        [
            acceptance_probability(sample_size, acceptance_number, rate)
            for rate in defect_rates
        ]
    )


def producer_risk(sample_size: int, acceptance_number: int, good_rate: float) -> float:
    """生産者危険 α。合格させたい不良率 good_rate のロットが、不合格になる確率。"""
    return 1 - acceptance_probability(sample_size, acceptance_number, good_rate)


def consumer_risk(sample_size: int, acceptance_number: int, bad_rate: float) -> float:
    """消費者危険 β。不合格にしたい不良率 bad_rate のロットが、合格になる確率。"""
    return acceptance_probability(sample_size, acceptance_number, bad_rate)
