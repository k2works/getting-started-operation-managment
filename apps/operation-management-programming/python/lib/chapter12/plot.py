"""店舗の品目の組の、支持度とリフト値の散布図。最小支持度で組を絞る。"""

import matplotlib.pyplot as plt
from matplotlib.figure import Figure

from lib.chapter11.pos import load_pos
from lib.chapter12.basket import association_rules, basket_table


def plot_rules(min_support_percent: int) -> Figure:
    """品目の組を、横に支持度（%）、縦にリフト値をとって点を打った図を返す。

    一度でも一緒に買われた組をすべて描き、支持度が min_support_percent 以上の
    組を、リフト値が 1 より大きいかどうかで塗り分ける。図の中の文字は英語にする。
    """
    baskets = basket_table(load_pos())
    rules = association_rules(baskets, min_support=1 / len(baskets))
    rules["support"] *= 100
    kept = rules["support"] >= min_support_percent
    above = rules["lift"] > 1
    fig, ax = plt.subplots()
    for name, rows, color in [
        ("dropped", ~kept, "lightgray"),
        ("lift > 1", kept & above, "tab:blue"),
        ("lift <= 1", kept & ~above, "tab:orange"),
    ]:
        ax.scatter(rules["support"][rows], rules["lift"][rows], color=color, label=name)
    ax.plot(
        [min_support_percent] * 2, [0, 3.5], "--", color="tab:red", label="min support"
    )
    ax.plot([0, 25], [1, 1], ":", color="black", label="lift = 1")
    ax.set_xlim(0, 25)
    ax.set_ylim(0, 3.5)
    ax.set_xlabel("Support (%)")
    ax.set_ylabel("Lift")
    ax.legend(loc="upper right")
    ax.set_title(f"Kept: {kept.sum()} rules (lift > 1: {(kept & above).sum()})")
    fig.tight_layout()
    plt.close(fig)
    return fig
