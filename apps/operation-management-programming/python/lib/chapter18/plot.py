"""2 つの都市の商圏の地図。格子の点ごとの A へ向かう割合を色で塗る。"""

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure

from lib.chapter18.trade_area import breaking_point, reilly_share_grid

# B の人口（千人）。A の人口と、2 つの都市の距離（km）は引数で変える
POPULATION_B = 100
GRID_X = np.linspace(-10, 30, 161)
GRID_Y = np.linspace(-15, 15, 121)


def plot_trade_area(pop_a: int, distance: int) -> Figure:
    """A を原点、B を右へ distance の所に置いた商圏の地図を返す。

    図の中の文字は英語にする。
    """
    city_b = (distance, 0)
    share = reilly_share_grid(pop_a, POPULATION_B, (0, 0), city_b, GRID_X, GRID_Y)
    point = breaking_point(pop_a, POPULATION_B, distance)
    fig, ax = plt.subplots(figsize=(7, 4.5))
    image = ax.imshow(
        share,
        origin="lower",
        extent=(GRID_X[0], GRID_X[-1], GRID_Y[0], GRID_Y[-1]),
        cmap="coolwarm_r",
        vmin=0,
        vmax=1,
    )
    fig.colorbar(image, ax=ax, label="Share going to A")
    ax.contour(GRID_X, GRID_Y, share, levels=[0.5], colors="black")
    ax.scatter([0, distance], [0, 0], color="black")
    ax.annotate("A", (0, 0), xytext=(4, 4), textcoords="offset points")
    ax.annotate("B", city_b, xytext=(4, 4), textcoords="offset points")
    ax.plot([point], [0], marker="x", color="white", markersize=10)
    ax.set_xlabel("km")
    ax.set_ylabel("km")
    ax.set_title(f"A {pop_a}k vs B {POPULATION_B}k: breaking point {point:.1f} km")
    fig.tight_layout()
    plt.close(fig)
    return fig
