import matplotlib.pyplot as plt
import numpy as np
import pytest
from matplotlib.patches import Rectangle

from lib.chapter11.plot import plot_pareto


def test_売上の多い順に10品目の棒を立てる() -> None:
    left, _ = plot_pareto(70, 90).axes
    bars = [patch for patch in left.patches if isinstance(patch, Rectangle)]
    assert [bar.get_height() for bar in bars][:2] == [40000, 25020]
    labels = [label.get_text() for label in left.get_xticklabels()]
    assert labels[:3] == ["milk", "bread", "tea"]
    assert len(bars) == 10


def test_棒をABCの区分で塗り分ける() -> None:
    left, _ = plot_pareto(70, 90).axes
    colors = [patch.get_facecolor() for patch in left.patches]
    assert colors[3] != colors[4]
    assert colors[7] != colors[8]
    assert colors[0] == colors[3]


def test_累積構成比の折れ線は100パーセントで終わる() -> None:
    _, right = plot_pareto(70, 90).axes
    cumulative = np.asarray(right.lines[0].get_ydata())
    assert cumulative[0] == pytest.approx(26.68, abs=0.01)
    assert cumulative[-1] == pytest.approx(100)


def test_境界の線を引く() -> None:
    _, right = plot_pareto(60, 85).axes
    lines = {str(line.get_label()): line for line in right.lines}
    assert np.asarray(lines["A limit"].get_ydata()).tolist() == [60, 60]
    assert np.asarray(lines["B limit"].get_ydata()).tolist() == [85, 85]


@pytest.mark.parametrize(
    ("a", "b", "title"),
    [
        (70, 90, "A: 4 items, B: 4 items, C: 2 items"),
        (50, 85, "A: 2 items, B: 5 items, C: 3 items"),
    ],
)
def test_題名に区分ごとの品目の数を書く(a: int, b: int, title: str) -> None:
    left, _ = plot_pareto(a, b).axes
    assert left.get_title() == title


def test_軸の範囲は動かさない() -> None:
    for a, b in [(50, 85), (80, 95)]:
        left, right = plot_pareto(a, b).axes
        assert left.get_ylim() == (0, 45000)
        assert right.get_ylim() == (0, 105)


def test_pyplotに図を残さない() -> None:
    plt.close("all")
    plot_pareto(70, 90)
    assert plt.get_fignums() == []
