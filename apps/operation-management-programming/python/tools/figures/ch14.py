"""第 14 章の図の登録。"""

from collections.abc import Callable

from matplotlib.figure import Figure

from lib.chapter14.plot import plot_network

FIGURES: dict[str, Callable[[], Figure]] = {
    "ch14-network": lambda: plot_network(c_duration=4),
}
