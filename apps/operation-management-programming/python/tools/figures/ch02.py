"""第 2 章の図の登録。"""

from collections.abc import Callable

from matplotlib.figure import Figure

from lib.chapter02.plot import plot_markup

FIGURES: dict[str, Callable[[], Figure]] = {
    "ch02-markup": lambda: plot_markup(cost=700, markup_percent=30),
}
