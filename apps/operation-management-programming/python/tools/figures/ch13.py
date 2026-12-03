"""第 13 章の図の登録。"""

from collections.abc import Callable

from matplotlib.figure import Figure

from lib.chapter13.plot import plot_cross_ratio

FIGURES: dict[str, Callable[[], Figure]] = {
    "ch13-cross-ratio": lambda: plot_cross_ratio(margin_percent=30, turnover=3.0),
}
