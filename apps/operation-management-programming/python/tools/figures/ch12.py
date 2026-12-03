"""第 12 章の図の登録。"""

from collections.abc import Callable

from matplotlib.figure import Figure

from lib.chapter12.plot import plot_rules

FIGURES: dict[str, Callable[[], Figure]] = {
    "ch12-basket-rules": lambda: plot_rules(min_support_percent=5),
}
