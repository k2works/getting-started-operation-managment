"""部門の交差比率の図。横に商品回転率、縦に粗利益率をとり、計画の点を動かす。"""

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure

from lib.chapter13.budget import department_indicators, load_departments

# 交差比率の曲線の値と色
CURVES = {0.5: "tab:gray", 1.0: "tab:green", 2.0: "tab:purple"}


def plot_cross_ratio(margin_percent: int, turnover: float) -> Figure:
    """部門の点と、交差比率が同じになる曲線と、計画の点の図を返す。

    計画の点は、粗利益率 margin_percent（%）と商品回転率 turnover（1 か月の回数）。
    図の中の文字は英語にする。
    """
    table = department_indicators(load_departments())
    fig, ax = plt.subplots()
    ax.scatter(table["turnover"], table["margin_rate"] * 100, color="tab:blue")
    for name, row in table.iterrows():
        ax.annotate(str(name), (row["turnover"], row["margin_rate"] * 100))
    x = np.linspace(0.2, 6, 100)
    for level, color in CURVES.items():
        ax.plot(x, level / x * 100, "--", color=color, label=f"cross ratio {level}")
    ax.scatter([turnover], [margin_percent], color="tab:red", marker="*", s=200)
    ax.set_xlim(0, 6)
    ax.set_ylim(0, 50)
    ax.set_xlabel("Stock turnover (times per month)")
    ax.set_ylabel("Gross margin (%)")
    ax.legend(loc="lower left")
    ratio = margin_percent / 100 * turnover
    ax.set_title(f"Plan: {margin_percent}% x {turnover:.1f} = cross ratio {ratio:.2f}")
    fig.tight_layout()
    plt.close(fig)
    return fig
