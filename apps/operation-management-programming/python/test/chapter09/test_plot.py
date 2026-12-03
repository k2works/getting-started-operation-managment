import matplotlib.pyplot as plt
import numpy as np
import pytest
from matplotlib.figure import Figure

from lib.chapter09.plot import plot_forecast, plot_trend


def _lines(fig: Figure) -> dict[str, tuple[list[float], list[float]]]:
    """凡例の名前 -> (x の値, y の値)。"""
    (ax,) = fig.axes
    return {
        str(line.get_label()): (
            np.asarray(line.get_xdata()).tolist(),
            np.asarray(line.get_ydata()).tolist(),
        )
        for line in ax.lines
    }


def test_24か月の実績を描く() -> None:
    months, demand = _lines(plot_forecast(0.3, 3))["Actual"]
    assert months == list(range(1, 25))
    assert demand[:3] == [395, 422, 473]


def test_指数平滑法は1か月目から25か月目まで予測する() -> None:
    months, forecast = _lines(plot_forecast(0.3, 3))["Smoothing a=0.3"]
    assert months == list(range(1, 26))
    assert forecast[:3] == pytest.approx([395, 395, 403.1])


def test_移動平均は期間の次の月から25か月目まで予測する() -> None:
    months, forecast = _lines(plot_forecast(0.3, 3))["Moving avg 3"]
    assert months == list(range(4, 26))
    assert forecast[0] == pytest.approx(430)
    assert forecast[-1] == pytest.approx(546.3, abs=0.1)


def test_題名に2つの予測の誤差を書く() -> None:
    (ax,) = plot_forecast(0.3, 3).axes
    assert ax.get_title() == "MAD: smoothing 29.7, moving avg 27.8"


def test_αが小さいと指数平滑法の誤差が大きい() -> None:
    (ax,) = plot_forecast(0.1, 2).axes
    assert ax.get_title() == "MAD: smoothing 53.6, moving avg 27.3"


def test_軸の範囲は動かさない() -> None:
    for alpha, window in [(0.1, 2), (0.9, 6)]:
        (ax,) = plot_forecast(alpha, window).axes
        assert ax.get_xlim() == (1, 25)
        assert ax.get_ylim() == (300, 650)


def test_pyplotに図を残さない() -> None:
    plt.close("all")
    plot_forecast(0.3, 3)
    assert plt.get_fignums() == []


def test_散布図に24か月の点を打つ() -> None:
    (ax,) = plot_trend("A").axes
    points = np.asarray(ax.collections[0].get_offsets())
    assert points[:2].tolist() == [[1, 395], [2, 422]]
    assert points.shape == (24, 2)


def test_最小二乗法の直線を1か月目から24か月目まで引く() -> None:
    months, trend = _lines(plot_trend("A"))["Least squares"]
    assert months == [1, 24]
    assert trend == pytest.approx([416.1, 574.9], abs=0.1)


@pytest.mark.parametrize(
    ("product", "title"),
    [
        ("A", "Product A: +6.9 units per month"),
        ("C", "Product C: -5.1 units per month"),
    ],
)
def test_題名に1か月あたりの増減を書く(product: str, title: str) -> None:
    (ax,) = plot_trend(product).axes
    assert ax.get_title() == title


def test_散布図の軸の範囲は製品によらない() -> None:
    for product in ["A", "B", "C"]:
        (ax,) = plot_trend(product).axes
        assert ax.get_xlim() == (0, 25)
        assert ax.get_ylim() == (0, 700)
