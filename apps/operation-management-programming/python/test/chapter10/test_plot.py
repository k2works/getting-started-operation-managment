import matplotlib.pyplot as plt
import numpy as np
import pytest
from matplotlib.axes import Axes
from matplotlib.patches import Rectangle

from lib.chapter10.plot import plot_control_chart, plot_histogram, plot_oc_curve


def _lines(ax: Axes) -> dict[str, tuple[list[float], list[float]]]:
    """凡例の名前 -> (x の値, y の値)。"""
    return {
        str(line.get_label()): (
            np.asarray(line.get_xdata()).tolist(),
            np.asarray(line.get_ydata()).tolist(),
        )
        for line in ax.lines
    }


def test_管理図はX管理図とR管理図の2枚() -> None:
    top, bottom = plot_control_chart().axes
    assert top.get_title() == "Xbar (mm): out of control [17]"
    assert bottom.get_title() == "R (mm): out of control none"


def test_X管理図に20群の平均と3本の線を引く() -> None:
    top, _ = plot_control_chart().axes
    lines = _lines(top)
    assert lines["Xbar (mm)"][0] == list(range(1, 21))
    assert lines["Xbar (mm)"][1][:2] == pytest.approx([49.96, 49.974])
    assert lines["CL"] == ([1, 20], pytest.approx([50.0445, 50.0445]))
    assert lines["UCL"][1] == pytest.approx([50.1896, 50.1896], abs=1e-4)
    assert lines["LCL"][1] == pytest.approx([49.8994, 49.8994], abs=1e-4)


def test_R管理図の下方管理限界は0() -> None:
    _, bottom = plot_control_chart().axes
    lines = _lines(bottom)
    assert lines["LCL"][1] == [0, 0]
    assert lines["UCL"][1] == pytest.approx([0.5317, 0.5317], abs=1e-4)


def test_外に出た点に印を付ける() -> None:
    top, bottom = plot_control_chart().axes
    marked = np.asarray(top.collections[0].get_offsets())
    assert marked.tolist() == [[17, pytest.approx(50.372)]]
    assert np.asarray(bottom.collections[0].get_offsets()).shape == (0, 2)


def test_ヒストグラムは100個を数え規格の外の数を題名に書く() -> None:
    (ax,) = plot_histogram().axes
    heights = [
        patch.get_height() for patch in ax.patches if isinstance(patch, Rectangle)
    ]
    assert sum(heights) == 100
    assert ax.get_title() == "100 parts: 2 out of spec"


def test_ヒストグラムに規格の上限と下限の線を引く() -> None:
    (ax,) = plot_histogram().axes
    assert [np.asarray(line.get_xdata())[0] for line in ax.lines] == [49.5, 50.5]


def test_OC曲線は不良率0で合格の確率1から下がる() -> None:
    (ax,) = plot_oc_curve(50, 1).axes
    rates, curve = _lines(ax)["OC curve"]
    assert rates[0] == 0
    assert rates[-1] == pytest.approx(0.2)
    assert curve[0] == 1
    assert curve == sorted(curve, reverse=True)


def test_OC曲線の題名に2つの危険を書く() -> None:
    (ax,) = plot_oc_curve(50, 1).axes
    assert ax.get_title() == "n=50, c=1: alpha 0.089, beta 0.034"


def test_合格判定個数を増やすと生産者危険が下がり消費者危険が上がる() -> None:
    (ax,) = plot_oc_curve(50, 3).axes
    assert ax.get_title() == "n=50, c=3: alpha 0.002, beta 0.250"


@pytest.mark.parametrize(("size", "number"), [(10, 0), (100, 5), (10, 5)])
def test_OC曲線の軸の範囲は動かさない(size: int, number: int) -> None:
    (ax,) = plot_oc_curve(size, number).axes
    assert ax.get_xlim() == (0, 0.2)
    assert ax.get_ylim() == (0, 1.05)


def test_pyplotに図を残さない() -> None:
    plt.close("all")
    plot_control_chart()
    plot_histogram()
    plot_oc_curve(50, 1)
    assert plt.get_fignums() == []
