"""第 16 章の図の登録。"""

from collections.abc import Callable

from matplotlib.figure import Figure

from lib.chapter16.plot import plot_di_and_value

FIGURES: dict[str, Callable[[], Figure]] = {
    "ch16-di-and-value": lambda: plot_di_and_value(p3_quantity=20, target_cost=1000),
}
