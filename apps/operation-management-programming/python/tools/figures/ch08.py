"""第 8 章の図の登録。"""

from collections.abc import Callable

from matplotlib.figure import Figure

from lib.chapter08.plot import plot_inventory_simulation

FIGURES: dict[str, Callable[[], Figure]] = {
    "ch08-inventory-simulation": lambda: plot_inventory_simulation(
        service_percent=95, seed=4
    ),
}
