"""店舗の品目別の売上のパレート図。棒を ABC の区分で塗り分ける。"""

import matplotlib.pyplot as plt
from matplotlib.figure import Figure

from lib.chapter11.pos import abc_classify, item_sales, load_pos

RANK_COLORS = {"A": "tab:blue", "B": "tab:orange", "C": "tab:gray"}


def plot_pareto(a_percent: int, b_percent: int) -> Figure:
    """売上の棒（左の軸、円）と、累積構成比の折れ線（右の軸、%）の図を返す。

    累積構成比が a_percent 以下を A、b_percent 以下を B、残りを C にする。
    図の中の文字は英語にする。
    """
    table = abc_classify(item_sales(load_pos()), a_percent / 100, b_percent / 100)
    items = table.index.tolist()
    fig, ax = plt.subplots()
    colors = [RANK_COLORS[rank] for rank in table["rank"]]
    ax.bar(items, table["sales"], color=colors)
    ax.set_ylabel("Sales (yen)")
    ax.set_ylim(0, 45000)
    ax.tick_params(axis="x", labelrotation=45)
    right = ax.twinx()
    right.plot(items, table["cumulative"] * 100, color="black", marker="o")
    for name, level, color in [
        ("A limit", a_percent, "tab:green"),
        ("B limit", b_percent, "tab:red"),
    ]:
        right.plot([items[0], items[-1]], [level, level], "--", color=color, label=name)
    right.set_ylim(0, 105)
    right.set_ylabel("Cumulative share (%)")
    right.legend(loc="center right")
    counts = table["rank"].value_counts()
    ax.set_title(
        ", ".join(f"{rank}: {counts.get(rank, 0)} items" for rank in RANK_COLORS)
    )
    fig.tight_layout()
    plt.close(fig)
    return fig
