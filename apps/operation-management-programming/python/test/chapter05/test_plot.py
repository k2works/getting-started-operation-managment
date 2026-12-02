import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Rectangle

from lib.chapter05.plot import plot_line_balance


def _heights(cycle: int) -> list[float]:
    (ax,) = plot_line_balance(cycle).axes
    (container,) = ax.containers
    heights = []
    for bar in container:
        assert isinstance(bar, Rectangle)
        heights.append(bar.get_height())
    return heights


def test_工程ごとの作業時間を棒にする() -> None:
    assert _heights(60) == [55, 50, 45]
    assert _heights(90) == [85, 65]


def test_サイクルタイムの水平線を引く() -> None:
    (ax,) = plot_line_balance(60).axes
    (line,) = ax.get_lines()
    assert np.asarray(line.get_ydata()).tolist() == [60, 60]


def test_目盛りは工程の名前で題名に工程の数と編成効率を書く() -> None:
    (ax,) = plot_line_balance(60).axes
    assert [t.get_text() for t in ax.get_xticklabels()] == ["S1", "S2", "S3"]
    assert ax.get_title() == "Cycle 60 s: 3 stations, efficiency 83.3%"


def test_1つの工程にまとまると編成効率は1() -> None:
    (ax,) = plot_line_balance(150).axes
    assert ax.get_title() == "Cycle 150 s: 1 stations, efficiency 100.0%"


def test_縦軸はサイクルタイムの上に余白を取る() -> None:
    (ax,) = plot_line_balance(60).axes
    assert ax.get_ylim() == (0, 60 * 1.25)


def test_pyplotに図を残さない() -> None:
    plt.close("all")
    plot_line_balance(60)
    assert plt.get_fignums() == []
