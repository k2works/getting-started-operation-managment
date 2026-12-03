import matplotlib.pyplot as plt
import numpy as np
import pytest
from matplotlib.colors import to_hex
from matplotlib.patches import Rectangle

from lib.chapter16.plot import example_moves, plot_di_and_value


def test_例の経路を隣り合う工程の間の運搬にする() -> None:
    moves = example_moves(20)
    assert len(moves) == 13
    assert moves.iloc[-1].tolist() == ["paint", "ship", 20]


def test_左は部門の組ごとの距離と運搬量の点() -> None:
    ax = plot_di_and_value(20, 1000).axes[0]
    points = np.asarray(ax.collections[0].get_offsets())
    assert len(points) == 9
    assert points[0].tolist() == [30, 60]


def test_右は機能ごとの価値の棒で_1を下回る棒を赤にする() -> None:
    ax = plot_di_and_value(20, 1000).axes[1]
    bars = [patch for patch in ax.patches if isinstance(patch, Rectangle)]
    assert [bar.get_height() for bar in bars] == pytest.approx(
        [400 / 450, 0.75, 4 / 3, 0.5]
    )
    red = [to_hex(bar.get_facecolor()) == to_hex("tab:red") for bar in bars]
    assert red == [True, True, False, True]


@pytest.mark.parametrize(
    ("p3_quantity", "target_cost", "titles"),
    [
        (20, 1000, ["DI chart: total D x I 6550", "Value index: target cost 1000"]),
        (0, 1200, ["DI chart: total D x I 4650", "Value index: target cost 1200"]),
    ],
)
def test_題名にDIの合計と目標コストを書く(
    p3_quantity: int, target_cost: int, titles: list[str]
) -> None:
    fig = plot_di_and_value(p3_quantity, target_cost)
    assert [ax.get_title() for ax in fig.axes] == titles


def test_軸の範囲は動かさない() -> None:
    for p3_quantity, target_cost in [(0, 600), (80, 1400)]:
        left, right = plot_di_and_value(p3_quantity, target_cost).axes
        assert (left.get_xlim(), left.get_ylim()) == ((0, 40), (0, 160))
        assert right.get_ylim() == (0, 2.5)


def test_pyplotに図を残さない() -> None:
    plt.close("all")
    plot_di_and_value(20, 1000)
    assert plt.get_fignums() == []
