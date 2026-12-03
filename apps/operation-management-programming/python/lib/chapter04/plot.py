"""標準時間の図。外掛け法と内掛け法の 2 本の棒に、正味時間と余裕時間を積む。"""

import matplotlib.pyplot as plt
from matplotlib.figure import Figure

from lib.chapter04.standard_time import (
    normal_time,
    standard_time_external,
    standard_time_internal,
)

OBSERVED_SECONDS = 50.0


def plot_standard_time(rating_percent: int, allowance_percent: int) -> Figure:
    """観測時間 50 秒の作業の、レイティング係数と余裕率（どちらもパーセント）から、
    2 つの方式の標準時間の図を返す。

    図の中の文字は英語にする。
    """
    normal = normal_time(OBSERVED_SECONDS, rating_percent)
    rate = allowance_percent / 100
    totals = [
        standard_time_external(normal, rate),
        standard_time_internal(normal, rate),
    ]
    fig, ax = plt.subplots()
    ax.bar([0, 1], [normal, normal], label="Normal", color="tab:blue")
    allowances = [total - normal for total in totals]
    ax.bar([0, 1], allowances, bottom=normal, label="Allowance", color="tab:orange")
    ax.set_xticks([0, 1], ["External", "Internal"])
    ax.set_ylabel("seconds")
    ax.set_title(
        f"Normal {normal:.1f} s, external {totals[0]:.1f} s, internal {totals[1]:.1f} s"
    )
    ax.set_ylim(0, max(totals) * 1.25)
    ax.legend(loc="upper center", ncols=2)
    fig.tight_layout()
    plt.close(fig)
    return fig
