import matplotlib.pyplot as plt
import numpy as np
import pytest
from matplotlib.patches import Rectangle

from lib.chapter04.plot import plot_standard_time


def _bars(rating: int, allowance: int) -> dict[str, list[tuple[float, float, float]]]:
    """凡例の名前 -> [(棒の中心の x, 下端, 高さ), ...]。"""
    (ax,) = plot_standard_time(rating, allowance).axes
    found = {}
    for container in ax.containers:
        rows = []
        for bar in container:
            assert isinstance(bar, Rectangle)
            center = bar.get_x() + bar.get_width() / 2
            rows.append((center, bar.get_y(), bar.get_height()))
        found[str(container.get_label())] = rows
    return found


def test_外掛けと内掛けの2本に正味時間と余裕時間を積む() -> None:
    bars = _bars(rating=120, allowance=20)
    assert bars["Normal"] == [(0, 0, 60), (1, 0, 60)]
    (external, internal) = bars["Allowance"]
    assert external == (0, 60, pytest.approx(12))
    assert internal == (1, 60, pytest.approx(15))


def test_題名と目盛りに方式と時間を書く() -> None:
    (ax,) = plot_standard_time(120, 20).axes
    assert ax.get_title() == "Normal 60.0 s, external 72.0 s, internal 75.0 s"
    assert [t.get_text() for t in ax.get_xticklabels()] == ["External", "Internal"]


def test_棒は目盛りの位置に置く() -> None:
    (ax,) = plot_standard_time(120, 20).axes
    assert np.asarray(ax.get_xticks()).tolist() == [0, 1]


def test_余裕率が0なら余裕時間の高さは0() -> None:
    bars = _bars(rating=100, allowance=0)
    assert bars["Allowance"] == [(0, 50, 0), (1, 50, 0)]
    (ax,) = plot_standard_time(100, 0).axes
    assert ax.get_title() == "Normal 50.0 s, external 50.0 s, internal 50.0 s"


def test_縦軸は0から始まり長いほうの上に凡例の余白を取る() -> None:
    (ax,) = plot_standard_time(120, 20).axes
    assert ax.get_ylim() == pytest.approx((0, 75 * 1.25))


def test_pyplotに図を残さない() -> None:
    plt.close("all")
    plot_standard_time(120, 20)
    assert plt.get_fignums() == []
