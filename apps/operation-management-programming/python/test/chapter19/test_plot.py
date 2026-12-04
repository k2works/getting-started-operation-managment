import matplotlib.pyplot as plt
import numpy as np
import pytest

from lib.chapter19.plot import plot_routes


def test_ルートごとにセンターを出て戻る線を引く() -> None:
    ax = plot_routes(10).axes[0]
    assert len(ax.lines) == 3
    first = np.asarray(ax.lines[0].get_xydata()).tolist()
    assert first == [[0, 0], [4, 6], [7, 3], [8, -2], [0, 0]]


def test_店とセンターの点を打つ() -> None:
    ax = plot_routes(10).axes[0]
    assert [len(np.asarray(c.get_offsets())) for c in ax.collections] == [6, 1]


@pytest.mark.parametrize(
    ("capacity", "title"),
    [
        (10, "Capacity 10: 3 routes, 61.5 km"),
        (22, "Capacity 22: 1 routes, 48.0 km"),
    ],
)
def test_題名にルートの数と距離の合計を書く(capacity: int, title: str) -> None:
    assert plot_routes(capacity).axes[0].get_title() == title


def test_地図の範囲は動かさない() -> None:
    for capacity in [6, 22]:
        ax = plot_routes(capacity).axes[0]
        assert (ax.get_xlim(), ax.get_ylim()) == ((-9, 11), (-9, 9))


def test_pyplotに図を残さない() -> None:
    plt.close("all")
    plot_routes(10)
    assert plt.get_fignums() == []
