import matplotlib.pyplot as plt
import numpy as np
import pytest

from lib.chapter12.plot import plot_rules


def points(min_support_percent: int) -> dict[str, np.ndarray]:
    ax = plot_rules(min_support_percent).axes[0]
    return {
        str(group.get_label()): np.asarray(group.get_offsets())
        for group in ax.collections
    }


def test_一度でも一緒に買われた組を_残す組と外す組に分けて点を打つ() -> None:
    groups = points(5)
    assert len(groups["lift > 1"]) == 6
    assert len(groups["lift <= 1"]) == 16
    assert sum(len(group) for group in groups.values()) == 90


def test_点の横はパーセントの支持度_縦はリフト値() -> None:
    top = points(10)["lift > 1"]
    assert top[:, 0].max() == pytest.approx(22.92, abs=0.01)
    assert top[:, 1].max() == pytest.approx(3.023, abs=1e-3)


def test_最小支持度の線とリフト値1の線を引く() -> None:
    ax = plot_rules(8).axes[0]
    lines = {str(line.get_label()): line for line in ax.lines}
    assert np.asarray(lines["min support"].get_xdata()).tolist() == [8, 8]
    assert np.asarray(lines["lift = 1"].get_ydata()).tolist() == [1, 1]


@pytest.mark.parametrize(
    ("percent", "title"),
    [(5, "Kept: 22 rules (lift > 1: 6)"), (10, "Kept: 4 rules (lift > 1: 4)")],
)
def test_題名に残った組の数を書く(percent: int, title: str) -> None:
    assert plot_rules(percent).axes[0].get_title() == title


def test_軸の範囲は動かさない() -> None:
    for percent in [1, 20]:
        ax = plot_rules(percent).axes[0]
        assert ax.get_xlim() == (0, 25)
        assert ax.get_ylim() == (0, 3.5)


def test_pyplotに図を残さない() -> None:
    plt.close("all")
    plot_rules(5)
    assert plt.get_fignums() == []
