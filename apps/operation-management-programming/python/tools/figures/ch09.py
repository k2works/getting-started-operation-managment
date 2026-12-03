"""第 9 章の図の登録。"""

from collections.abc import Callable

from matplotlib.figure import Figure

from lib.chapter09.plot import plot_forecast, plot_trend

FIGURES: dict[str, Callable[[], Figure]] = {
    "ch09-demand-trend": lambda: plot_trend("A"),
    "ch09-demand-forecast": lambda: plot_forecast(alpha=0.3, window=3),
}
