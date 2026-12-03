"""定量発注方式の在庫の動き。乱数の需要で 90 日を進め、発注点と安全在庫の線を引く。"""

import matplotlib.pyplot as plt
from matplotlib.figure import Figure

from lib.chapter07.inventory import reorder_point
from lib.chapter08.safety_stock import safety_stock
from lib.chapter08.simulation import generate_demands, simulate_fixed_quantity

MEAN, STD, DAYS = 20, 8, 90
LEAD_TIME, ORDER_QUANTITY, INITIAL = 4, 100, 150


def plot_inventory_simulation(service_percent: int, seed: int) -> Figure:
    """1 日の需要が平均 20 個・標準偏差 8 個、調達期間 4 日、発注量 100 個の図を返す。

    サービス率（パーセント）から安全在庫と発注点を決める。図の中の文字は英語にする。
    """
    demands = generate_demands(MEAN, STD, DAYS, seed)
    safety = safety_stock(service_percent / 100, STD, LEAD_TIME)
    point = reorder_point(MEAN, LEAD_TIME, safety)
    log = simulate_fixed_quantity(demands, LEAD_TIME, INITIAL, point, ORDER_QUANTITY)
    days = list(range(1, DAYS + 1))
    fig, ax = plt.subplots()
    ax.plot(days, log.stock, label="Stock")
    ax.plot([1, DAYS], [point, point], linestyle="--", label="Reorder point")
    ax.plot([1, DAYS], [safety, safety], linestyle=":", label="Safety stock")
    ax.set_xlim(1, DAYS)
    ax.set_ylim(0, 250)
    ax.set_xlabel("Day")
    ax.set_ylabel("Units in stock")
    ax.set_title(
        f"Service {service_percent}%: safety stock {safety}, "
        f"shortage {log.shortage} units"
    )
    ax.legend(loc="upper right")
    fig.tight_layout()
    plt.close(fig)
    return fig
