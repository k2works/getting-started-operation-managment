"""第 11 章の図の登録。"""

from collections.abc import Callable

from matplotlib.figure import Figure

from lib.chapter11.plot import plot_pareto

FIGURES: dict[str, Callable[[], Figure]] = {
    "ch11-pareto": lambda: plot_pareto(a_percent=70, b_percent=90),
}
