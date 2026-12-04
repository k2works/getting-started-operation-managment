"""第 20 章の図の登録。"""

from collections.abc import Callable

from matplotlib.figure import Figure

from lib.chapter20.plot import plot_basket_value

FIGURES: dict[str, Callable[[], Figure]] = {
    "ch20-basket-value": lambda: plot_basket_value(stop_rate=0.4, purchase_rate=0.3),
}
