import matplotlib.pyplot as plt
import numpy as np
import pytest

from lib.chapter18.plot import GRID_X, GRID_Y, plot_trade_area


def test_格子の割合を0から1の色で塗る() -> None:
    ax = plot_trade_area(400, 15).axes[0]
    image = ax.get_images()[0]
    assert np.asarray(image.get_array()).shape == (len(GRID_Y), len(GRID_X))
    assert image.get_clim() == (0, 1)


def test_2つの都市の点と分岐点の印を描く() -> None:
    ax = plot_trade_area(400, 15).axes[0]
    cities = np.asarray(ax.collections[-1].get_offsets())
    assert cities.tolist() == [[0, 0], [15, 0]]
    assert np.asarray(ax.lines[0].get_xdata()).tolist() == [10]


@pytest.mark.parametrize(
    ("pop_a", "distance", "title"),
    [
        (400, 15, "A 400k vs B 100k: breaking point 10.0 km"),
        (100, 20, "A 100k vs B 100k: breaking point 10.0 km"),
    ],
)
def test_題名に人口と分岐点の距離を書く(pop_a: int, distance: int, title: str) -> None:
    assert plot_trade_area(pop_a, distance).axes[0].get_title() == title


def test_地図の範囲は動かさない() -> None:
    for pop_a, distance in [(50, 5), (400, 25)]:
        ax = plot_trade_area(pop_a, distance).axes[0]
        assert ax.get_images()[0].get_extent() == [-10, 30, -15, 15]


def test_pyplotに図を残さない() -> None:
    plt.close("all")
    plot_trade_area(400, 15)
    assert plt.get_fignums() == []
