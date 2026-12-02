"""第 4 章の図の登録。"""

from collections.abc import Callable

from matplotlib.figure import Figure

from lib.chapter04.plot import plot_standard_time

FIGURES: dict[str, Callable[[], Figure]] = {
    "ch04-standard-time": lambda: plot_standard_time(
        rating_percent=120, allowance_percent=20
    ),
}
