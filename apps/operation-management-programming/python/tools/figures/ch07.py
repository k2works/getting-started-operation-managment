"""第 7 章の図の登録。"""

from collections.abc import Callable

from matplotlib.figure import Figure

from lib.chapter07.plot import plot_inventory_cost

FIGURES: dict[str, Callable[[], Figure]] = {
    "ch07-inventory-cost": lambda: plot_inventory_cost(
        order_cost=2000, holding_rate_percent=24
    ),
}
