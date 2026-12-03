"""ワークサンプリング。瞬間の観測を重ねて、作業の比率を推定する。"""

import math
import random
from statistics import NormalDist


def required_observations(ratio: float, error: float, confidence: float = 0.95) -> int:
    """必要な観測回数 = z² × p ×（1 − p）÷ 誤差²（切り上げ）。

    z は、信頼度に対する両側の値（95% なら約 1.96）。誤差は、比率の差（0.02 は ±2%）。
    """
    if not 0 < ratio < 1:
        raise ValueError("比率は 0 より大きく 1 より小さくなければならない")
    if not 0 < error < 1 or not 0 < confidence < 1:
        raise ValueError("誤差と信頼度は 0 より大きく 1 より小さくなければならない")
    z = NormalDist().inv_cdf((1 + confidence) / 2)
    return math.ceil(z**2 * ratio * (1 - ratio) / error**2)


def simulate_work_sampling(ratio: float, observations: int, seed: int) -> float:
    """本当の比率が ratio の作業を、observations 回観測したときの、観測の比率。"""
    if not 0 <= ratio <= 1:
        raise ValueError("比率は 0 以上 1 以下でなければならない")
    if observations < 1:
        raise ValueError("観測回数は 1 以上でなければならない")
    generator = random.Random(seed)
    hits = sum(generator.random() < ratio for _ in range(observations))
    return hits / observations
