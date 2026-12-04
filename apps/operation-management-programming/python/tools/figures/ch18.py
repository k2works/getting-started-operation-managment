"""第 18 章の図の登録。"""

from collections.abc import Callable

from matplotlib.figure import Figure

from lib.chapter18.plot import plot_trade_area

FIGURES: dict[str, Callable[[], Figure]] = {
    "ch18-trade-area": lambda: plot_trade_area(pop_a=400, distance=15),
}
