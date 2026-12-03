import matplotlib.pyplot as plt
import numpy as np
import pytest

from lib.chapter13.plot import plot_cross_ratio


def test_部門を商品回転率と粗利益率の点で打ち_名前を添える() -> None:
    ax = plot_cross_ratio(30, 3.0).axes[0]
    departments = np.asarray(ax.collections[0].get_offsets())
    assert len(departments) == 5
    assert departments[1].tolist() == pytest.approx([3.0, 26.61], abs=0.01)
    names = [text.get_text() for text in ax.texts]
    assert names == ["produce", "dairy", "bakery", "drinks", "snacks"]


def test_交差比率が同じになる曲線を引く() -> None:
    ax = plot_cross_ratio(30, 3.0).axes[0]
    curves = {str(line.get_label()): line for line in ax.lines}
    one = curves["cross ratio 1.0"]
    x = np.asarray(one.get_xdata())
    y = np.asarray(one.get_ydata())
    assert (x * y / 100).tolist() == pytest.approx([1.0] * len(x))
    assert set(curves) >= {"cross ratio 0.5", "cross ratio 2.0"}


@pytest.mark.parametrize(
    ("margin", "turnover", "title"),
    [
        (30, 3.0, "Plan: 30% x 3.0 = cross ratio 0.90"),
        (25, 4.5, "Plan: 25% x 4.5 = cross ratio 1.12"),
    ],
)
def test_計画の点を打ち_題名に交差比率を書く(
    margin: int, turnover: float, title: str
) -> None:
    ax = plot_cross_ratio(margin, turnover).axes[0]
    plan = np.asarray(ax.collections[1].get_offsets())
    assert plan.tolist() == [[turnover, margin]]
    assert ax.get_title() == title


def test_軸の範囲は動かさない() -> None:
    for margin, turnover in [(10, 0.5), (50, 6.0)]:
        ax = plot_cross_ratio(margin, turnover).axes[0]
        assert ax.get_xlim() == (0, 6)
        assert ax.get_ylim() == (0, 50)


def test_pyplotに図を残さない() -> None:
    plt.close("all")
    plot_cross_ratio(30, 3.0)
    assert plt.get_fignums() == []
