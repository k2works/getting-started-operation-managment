import matplotlib.pyplot as plt
import pytest
from matplotlib.patches import Rectangle

from lib.chapter15.plot import plot_gantt


def bars(e_first: int, panel: int) -> list[Rectangle]:
    ax = plot_gantt(e_first).axes[panel]
    return [patch for patch in ax.patches if isinstance(patch, Rectangle)]


def test_上は元の順_下はジョンソン法の順で_2台の機械の棒を立てる() -> None:
    for panel in [0, 1]:
        assert len(bars(2, panel)) == 10


def test_棒の位置は仕事の始まりと長さ() -> None:
    first = bars(2, 1)[0]
    assert (first.get_x(), first.get_width()) == (0, 2)


@pytest.mark.parametrize(
    ("e_first", "titles"),
    [
        (2, ["Order ABCDE: makespan 30", "Johnson EACDB: makespan 25"]),
        (5, ["Order ABCDE: makespan 30", "Johnson ACDEB: makespan 26"]),
    ],
)
def test_題名に順序と総所要時間を書く(e_first: int, titles: list[str]) -> None:
    assert [ax.get_title() for ax in plot_gantt(e_first).axes] == titles


def test_軸の範囲は動かさない() -> None:
    for e_first in [1, 9]:
        for ax in plot_gantt(e_first).axes:
            assert ax.get_xlim() == (0, 35)


def test_pyplotに図を残さない() -> None:
    plt.close("all")
    plot_gantt(2)
    assert plt.get_fignums() == []
