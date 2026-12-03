"""第 15 章の図の登録。"""

from collections.abc import Callable

from matplotlib.figure import Figure

from lib.chapter15.plot import plot_gantt

FIGURES: dict[str, Callable[[], Figure]] = {
    "ch15-gantt": lambda: plot_gantt(e_first=2),
}
