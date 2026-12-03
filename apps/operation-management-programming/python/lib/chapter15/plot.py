"""2 台の機械のガントチャート。元の順とジョンソン法の順を上下に並べる。"""

import matplotlib.pyplot as plt
from matplotlib.axes import Axes
from matplotlib.figure import Figure

from lib.chapter15.scheduling import gantt_bars, johnson_order, makespan

# 例の仕事。（前の機械の時間、後の機械の時間）
EXAMPLE_JOBS = {"A": (3, 6), "B": (7, 2), "C": (4, 4), "D": (5, 8), "E": (2, 3)}
JOB_COLORS = {
    "A": "tab:blue",
    "B": "tab:orange",
    "C": "tab:green",
    "D": "tab:red",
    "E": "tab:purple",
}


def _draw(ax: Axes, order: list[str], jobs: dict[str, tuple[int, int]]) -> None:
    for bar in gantt_bars(order, jobs):
        row = 2 - bar.machine
        width = bar.end - bar.start
        ax.barh(row, width, left=bar.start, color=JOB_COLORS[bar.job])
        ax.text(bar.start + width / 2, row, bar.job, ha="center", va="center")
    ax.set_yticks([1, 0], ["M1", "M2"])
    ax.set_xlim(0, 35)


def plot_gantt(e_first: int) -> Figure:
    """仕事 E の前の機械の時間を e_first にして、2 つの順序のガントチャートを返す。

    図の中の文字は英語にする。
    """
    jobs = EXAMPLE_JOBS | {"E": (e_first, EXAMPLE_JOBS["E"][1])}
    given = sorted(jobs)
    best = johnson_order(jobs)
    fig, (top, bottom) = plt.subplots(2, 1, sharex=True)
    _draw(top, given, jobs)
    top.set_title(f"Order {''.join(given)}: makespan {makespan(given, jobs)}")
    _draw(bottom, best, jobs)
    bottom.set_title(f"Johnson {''.join(best)}: makespan {makespan(best, jobs)}")
    bottom.set_xlabel("Time")
    fig.tight_layout()
    plt.close(fig)
    return fig
