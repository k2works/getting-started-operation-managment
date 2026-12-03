"""需要の散布図と最小二乗法の直線、製品 A の実績と 2 つの予測を描く。"""

import matplotlib.pyplot as plt
from matplotlib.figure import Figure

from lib.chapter09.forecast import (
    exponential_smoothing,
    linear_trend,
    load_demand,
    mean_absolute_deviation,
    moving_average,
)


def plot_forecast(alpha: float, window: int) -> Figure:
    """24 か月の実績と、25 か月目までの 2 つの予測の図を返す。

    指数平滑法の最初の予測は、1 か月目の実績にする。誤差（MAD）は、
    2 つの予測がそろう window + 1 か月目から 24 か月目までで比べる。
    図の中の文字は英語にする。
    """
    actual = load_demand("A").tolist()
    smoothed = exponential_smoothing(actual, alpha, actual[0])
    averaged = moving_average(actual, window)
    months = list(range(1, len(actual) + 2))
    smoothed_mad = mean_absolute_deviation(
        actual[window:], smoothed[window:-1].tolist()
    )
    averaged_mad = mean_absolute_deviation(actual[window:], averaged[:-1].tolist())
    fig, ax = plt.subplots()
    ax.plot(months[:-1], actual, marker="o", label="Actual")
    ax.plot(months, smoothed, linestyle="--", label=f"Smoothing a={alpha:.1f}")
    ax.plot(months[window:], averaged, linestyle=":", label=f"Moving avg {window}")
    ax.set_xlim(1, len(months))
    ax.set_ylim(300, 650)
    ax.set_xlabel("Month")
    ax.set_ylabel("Demand (units)")
    ax.set_title(f"MAD: smoothing {smoothed_mad:.1f}, moving avg {averaged_mad:.1f}")
    ax.legend(loc="upper left")
    fig.tight_layout()
    plt.close(fig)
    return fig


def plot_trend(product: str) -> Figure:
    """月（1〜24）と需要の散布図に、最小二乗法の直線を重ねた図を返す。

    題名に、1 か月あたりの増減を書く。図の中の文字は英語にする。
    """
    actual = load_demand(product)
    slope, intercept = linear_trend(actual.tolist())
    months = list(range(1, len(actual) + 1))
    fig, ax = plt.subplots()
    ax.scatter(months, actual, label="Actual")
    # 期 0 が 1 か月目なので、月 m の直線の値は 切片 + 傾き × (m − 1)
    ends = [intercept, intercept + slope * (len(actual) - 1)]
    ax.plot([1, len(actual)], ends, linestyle="--", label="Least squares")
    ax.set_xlim(0, len(actual) + 1)
    ax.set_ylim(0, 700)
    ax.set_xlabel("Month")
    ax.set_ylabel("Demand (units)")
    ax.set_title(f"Product {product}: {slope:+.1f} units per month")
    ax.legend(loc="lower right")
    fig.tight_layout()
    plt.close(fig)
    return fig
