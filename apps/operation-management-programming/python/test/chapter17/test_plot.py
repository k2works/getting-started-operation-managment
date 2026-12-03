import matplotlib.pyplot as plt
import pytest
from matplotlib.patches import Rectangle

from lib.chapter17.plot import plot_time_losses


def bars(downtime: int, good: int) -> list[Rectangle]:
    ax = plot_time_losses(downtime, good).axes[0]
    return [patch for patch in ax.patches if isinstance(patch, Rectangle)]


def test_負荷時間と_残る時間とロスの棒を立てる() -> None:
    drawn = bars(60, 684)
    assert len(drawn) == 7
    assert [bar.get_width() for bar in drawn] == [480, 420, 60, 360, 60, 342, 18]


def test_ロスの棒は残る時間の右に続ける() -> None:
    loss = bars(60, 684)[2]
    assert (loss.get_x(), loss.get_y() + loss.get_height() / 2) == (420, 2)


@pytest.mark.parametrize(
    ("downtime", "good", "title"),
    [
        (60, 684, "OEE 71.2% (value time 342 / 480)"),
        (0, 720, "OEE 75.0% (value time 360 / 480)"),
    ],
)
def test_題名に設備総合効率と価値稼働時間を書く(
    downtime: int, good: int, title: str
) -> None:
    assert plot_time_losses(downtime, good).axes[0].get_title() == title


def test_軸の範囲は動かさない() -> None:
    for downtime, good in [(0, 540), (120, 720)]:
        assert plot_time_losses(downtime, good).axes[0].get_xlim() == (0, 700)


def test_pyplotに図を残さない() -> None:
    plt.close("all")
    plot_time_losses(60, 684)
    assert plt.get_fignums() == []
