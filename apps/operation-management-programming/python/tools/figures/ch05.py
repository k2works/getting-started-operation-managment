"""第 5 章の図の登録。"""

from collections.abc import Callable

from matplotlib.figure import Figure

from lib.chapter05.plot import plot_line_balance

FIGURES: dict[str, Callable[[], Figure]] = {
    "ch05-pitch-diagram": lambda: plot_line_balance(cycle=60),
}
