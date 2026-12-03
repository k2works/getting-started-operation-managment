"""在庫の費用曲線。発注量ごとに、発注費・保管費・在庫費用を描き、経済的発注量に印を付ける。"""

import matplotlib.pyplot as plt
from matplotlib.figure import Figure

from lib.chapter07.inventory import eoq, total_inventory_cost

ANNUAL_DEMAND = 1200
UNIT_COST = 500


def plot_inventory_cost(order_cost: int, holding_rate_percent: int) -> Figure:
    """年間の需要 1,200 個、単価 500 円の品目の、在庫費用の図を返す。

    保管費は、単価 × 保管費用率（パーセント）。図の中の文字は英語にする。
    """
    holding_cost = UNIT_COST * holding_rate_percent / 100
    quantities = list(range(20, 801, 20))
    ordering = [ANNUAL_DEMAND / q * order_cost for q in quantities]
    holding = [q / 2 * holding_cost for q in quantities]
    totals = [
        total_inventory_cost(ANNUAL_DEMAND, order_cost, holding_cost, q)
        for q in quantities
    ]
    best = eoq(ANNUAL_DEMAND, order_cost, holding_cost)
    best_cost = total_inventory_cost(ANNUAL_DEMAND, order_cost, holding_cost, best)
    fig, ax = plt.subplots()
    ax.plot(quantities, ordering, linestyle="--", label="Ordering cost")
    ax.plot(quantities, holding, linestyle=":", label="Holding cost")
    ax.plot(quantities, totals, label="Total cost")
    ax.plot([best], [best_cost], "o", color="black", label="EOQ")
    ax.set_xlim(0, 800)
    ax.set_ylim(0, 100_000)
    ax.set_xlabel("Order quantity (units)")
    ax.set_ylabel("Cost per year (yen)")
    ax.yaxis.set_major_formatter("{x:,.0f}")
    ax.set_title(f"EOQ {best:.0f} units, total {best_cost:,.0f} yen/year")
    ax.legend()
    fig.tight_layout()
    plt.close(fig)
    return fig
