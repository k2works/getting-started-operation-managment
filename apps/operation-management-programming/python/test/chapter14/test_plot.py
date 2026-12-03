import matplotlib.pyplot as plt
import numpy as np
import pytest
from matplotlib.colors import to_hex
from matplotlib.text import Annotation

from lib.chapter14.plot import plot_network


def arrows(c_duration: int) -> list[Annotation]:
    ax = plot_network(c_duration).axes[0]
    return [text for text in ax.texts if isinstance(text, Annotation)]


def test_結合点を最早結合点時刻の位置に打つ() -> None:
    ax = plot_network(4).axes[0]
    nodes = np.asarray(ax.collections[0].get_offsets())
    assert nodes[:, 0].tolist() == [0, 3, 5, 8, 10]


def test_作業ごとに矢線を引き_クリティカルパスを赤にする() -> None:
    drawn = arrows(4)
    assert len(drawn) == 7
    colors = [to_hex(a.arrow_patch.get_edgecolor()) for a in drawn if a.arrow_patch]
    assert colors.count(to_hex("tab:red")) == 3


def test_ダミーは破線にする() -> None:
    styles = [a.arrow_patch.get_linestyle() for a in arrows(4) if a.arrow_patch]
    assert sum(style == "--" for style in styles) == 1


@pytest.mark.parametrize(
    ("c_duration", "title"),
    [
        (4, "Duration: 10 days, critical: B-D-E"),
        (6, "Duration: 11 days, critical: A-C-E"),
    ],
)
def test_題名に全体の所要時間とクリティカルパスを書く(
    c_duration: int, title: str
) -> None:
    assert plot_network(c_duration).axes[0].get_title() == title


def test_軸の範囲は動かさない() -> None:
    for c_duration in [1, 8]:
        ax = plot_network(c_duration).axes[0]
        assert ax.get_xlim() == (-1, 14)


def test_pyplotに図を残さない() -> None:
    plt.close("all")
    plot_network(4)
    assert plt.get_fignums() == []
