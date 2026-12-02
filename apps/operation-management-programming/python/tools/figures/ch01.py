"""第 1 章の図の登録。"""

from collections.abc import Callable

from matplotlib.figure import Figure

from lib.chapter01.plot import plot_yield

FIGURES: dict[str, Callable[[], Figure]] = {
    "ch01-yield": lambda: plot_yield(output=90, loss=30),
}
