import matplotlib.pyplot as plt
import numpy as np
import pytest
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle

from lib.chapter02.plot import plot_markup


def test_左の図は売価を原価と値入額に分けて積む() -> None:
    left, _ = plot_markup(cost=600, markup_percent=25).axes
    bars = {}
    for container in left.containers:
        (bar,) = list(container)
        assert isinstance(bar, Rectangle)
        bars[str(container.get_label())] = (bar.get_y(), bar.get_height())
    assert bars == {"Cost": (0, 600), "Markup": (600, 200)}
    assert left.get_title() == "Price 800 yen"


def test_左の棒は目盛りの位置に置く() -> None:
    left, _ = plot_markup(cost=600, markup_percent=25).axes
    assert np.asarray(left.get_xticks()).tolist() == [0]
    for container in left.containers:
        (bar,) = list(container)
        assert isinstance(bar, Rectangle)
        assert bar.get_x() + bar.get_width() / 2 == 0


def test_右の図は換算の曲線と今の値入率の点を描く() -> None:
    _, right = plot_markup(cost=600, markup_percent=25).axes
    curve, point = right.get_lines()
    assert isinstance(curve, Line2D)
    xs = np.asarray(curve.get_xdata()).tolist()
    ys = np.asarray(curve.get_ydata()).tolist()
    assert (xs[0], ys[0]) == (0, 0)
    assert xs[-1] == pytest.approx(0.9)
    assert ys[-1] == pytest.approx(9)
    assert np.asarray(point.get_xdata()).tolist() == [0.25]
    assert np.asarray(point.get_ydata()).tolist() == pytest.approx([1 / 3])
    assert right.get_title() == "On price 25.0% = on cost 33.3%"


def test_点は切り上げた売価から求めた値入率に置く() -> None:
    _, right = plot_markup(cost=1000, markup_percent=40).axes
    _, point = right.get_lines()
    assert np.asarray(point.get_xdata()).tolist() == [pytest.approx(667 / 1667)]


def test_値入率が0でも描ける() -> None:
    left, right = plot_markup(cost=500, markup_percent=0).axes
    assert left.get_title() == "Price 500 yen"
    assert right.get_title() == "On price 0.0% = on cost 0.0%"


def test_pyplotに図を残さない() -> None:
    plt.close("all")
    plot_markup(cost=600, markup_percent=25)
    assert plt.get_fignums() == []
