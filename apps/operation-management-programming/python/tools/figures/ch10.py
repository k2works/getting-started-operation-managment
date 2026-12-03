"""第 10 章の図の登録。"""

from collections.abc import Callable

from matplotlib.figure import Figure

from lib.chapter10.plot import plot_control_chart, plot_histogram, plot_oc_curve

FIGURES: dict[str, Callable[[], Figure]] = {
    "ch10-control-chart": plot_control_chart,
    "ch10-histogram": plot_histogram,
    "ch10-oc-curve": lambda: plot_oc_curve(sample_size=50, acceptance_number=1),
}
