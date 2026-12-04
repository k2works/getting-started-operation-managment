"""セービング法で作った配送のルートの地図。"""

import matplotlib.pyplot as plt
from matplotlib.figure import Figure

from lib.chapter19.routing import route_length, savings_routes

# 例の配送センター（原点）と 6 つの店の位置（km）と、届ける量（ケース）
EXAMPLE_DEPOT = (0.0, 0.0)
EXAMPLE_STORES = {
    "A": (4.0, 6.0),
    "B": (7.0, 3.0),
    "C": (8.0, -2.0),
    "D": (3.0, -6.0),
    "E": (-5.0, -4.0),
    "F": (-6.0, 5.0),
}
EXAMPLE_DEMANDS = {"A": 3, "B": 4, "C": 2, "D": 5, "E": 3, "F": 4}
ROUTE_COLORS = ["tab:blue", "tab:orange", "tab:green", "tab:red", "tab:purple"]


def plot_routes(capacity: int) -> Figure:
    """積載量 capacity のトラックで、セービング法のルートを描いた図を返す。

    図の中の文字は英語にする。
    """
    routes = savings_routes(EXAMPLE_DEPOT, EXAMPLE_STORES, EXAMPLE_DEMANDS, capacity)
    total = sum(route_length(EXAMPLE_DEPOT, EXAMPLE_STORES, r) for r in routes)
    fig, ax = plt.subplots(figsize=(6, 5))
    for route, color in zip(routes, ROUTE_COLORS * 2, strict=False):
        points = [EXAMPLE_DEPOT, *(EXAMPLE_STORES[name] for name in route)]
        points.append(EXAMPLE_DEPOT)
        ax.plot([p[0] for p in points], [p[1] for p in points], color=color)
    xs = [p[0] for p in EXAMPLE_STORES.values()]
    ys = [p[1] for p in EXAMPLE_STORES.values()]
    ax.scatter(xs, ys, color="black", zorder=3)
    for name, (x, y) in EXAMPLE_STORES.items():
        label = f"{name} ({EXAMPLE_DEMANDS[name]})"
        ax.annotate(label, (x, y), xytext=(5, 5), textcoords="offset points")
    ax.scatter([0], [0], marker="s", s=80, color="black", zorder=3)
    ax.annotate("DC", EXAMPLE_DEPOT, xytext=(5, -12), textcoords="offset points")
    ax.set_xlim(-9, 11)
    ax.set_ylim(-9, 9)
    ax.set_aspect("equal")
    ax.set_xlabel("km")
    ax.set_title(f"Capacity {capacity}: {len(routes)} routes, {total:.1f} km")
    fig.tight_layout()
    plt.close(fig)
    return fig
