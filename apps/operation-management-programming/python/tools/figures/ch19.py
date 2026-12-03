"""第 19 章の図の登録。"""

from collections.abc import Callable

from matplotlib.figure import Figure

from lib.chapter19.plot import plot_routes

FIGURES: dict[str, Callable[[], Figure]] = {
    "ch19-routes": lambda: plot_routes(capacity=10),
}
