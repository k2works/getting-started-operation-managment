"""第 17 章の図の登録。"""

from collections.abc import Callable

from matplotlib.figure import Figure

from lib.chapter17.plot import plot_time_losses

FIGURES: dict[str, Callable[[], Figure]] = {
    "ch17-time-losses": lambda: plot_time_losses(downtime=60, good=684),
}
