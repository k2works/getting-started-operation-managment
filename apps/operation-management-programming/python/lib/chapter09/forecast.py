"""需要予測。移動平均・加重移動平均・指数平滑法・最小二乗法と、流動数曲線。"""

import csv
import math
from pathlib import Path

import numpy as np

DEMAND_PATH = Path(__file__).resolve().parents[2] / "data" / "factory_demand.csv"


def load_demand(product: str) -> np.ndarray:
    """架空の工場の、製品ごとの月別の需要の実績（古い順）を読み込む。"""
    with open(DEMAND_PATH, encoding="utf-8", newline="") as file:
        rows = list(csv.DictReader(file))
    if product == "month" or product not in rows[0]:
        raise ValueError(f"製品 {product} の需要がない")
    return np.array([int(row[product]) for row in rows])


def moving_average(values: list[int], window: int) -> np.ndarray:
    """直近 window 期の平均を、次の期の予測にする。並びの最後が、次の期の予測。"""
    if not 1 <= window <= len(values):
        raise ValueError("期間は 1 以上、実績の数以下でなければならない")
    return np.convolve(values, np.ones(window) / window, mode="valid")


def weighted_moving_average(values: list[int], weights: list[float]) -> np.ndarray:
    """直近の期に重みを掛けて足し、次の期の予測にする。重みは古い順に並べる。"""
    if any(w < 0 for w in weights) or not math.isclose(sum(weights), 1):
        raise ValueError("重みは 0 以上で、合計を 1 にしなければならない")
    # convolve は重みを逆の順に掛けるので、新しい順に並べ直して渡す
    return np.convolve(values, weights[::-1], mode="valid")


def exponential_smoothing(
    values: list[int], alpha: float, initial: float
) -> np.ndarray:
    """指数平滑法。次の予測 = 前の予測 + α ×（実績 − 前の予測）。

    最初の予測を initial にし、実績の数より 1 つ多い予測（最後が次の期）を返す。
    """
    if not 0 <= alpha <= 1:
        raise ValueError("平滑化定数 α は 0 以上 1 以下でなければならない")
    forecasts = np.empty(len(values) + 1)
    forecasts[0] = initial
    for t, actual in enumerate(values):
        forecasts[t + 1] = forecasts[t] + alpha * (actual - forecasts[t])
    return forecasts


def linear_trend(values: list[int]) -> tuple[float, float]:
    """期を 0, 1, 2, … として、最小二乗法の直線 y = 切片 + 傾き × 期 を求める。

    戻り値は（傾き, 切片）。
    """
    if len(values) < 2:
        raise ValueError("直線を引くには、実績が 2 つ以上いる")
    y = np.asarray(values, dtype=float)
    x = np.arange(len(y))
    dx = x - x.mean()
    slope = float((dx * (y - y.mean())).sum() / (dx**2).sum())
    return slope, float(y.mean() - slope * x.mean())


def mean_absolute_deviation(actual: list[int], forecast: list[float]) -> float:
    """平均絶対偏差（MAD）= 予測の誤差の大きさの平均。"""
    if len(actual) != len(forecast):
        raise ValueError("実績と予測の数が違う")
    errors = np.asarray(actual) - np.asarray(forecast)
    return float(np.abs(errors).mean())


def cumulative_flow(
    received: list[int], issued: list[int]
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """流動数曲線。受入の累計、払出の累計、その差（仕掛の数）を返す。"""
    if len(received) != len(issued):
        raise ValueError("受入と払出の期の数が違う")
    total_in = np.cumsum(received)
    total_out = np.cumsum(issued)
    if (total_out > total_in).any():
        raise ValueError("払出の累計が、受入の累計を超える")
    return total_in, total_out, total_in - total_out
