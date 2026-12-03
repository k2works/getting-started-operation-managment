"""客単価の地図。立寄率と買上率の格子ごとに、客単価を色で塗る。"""

from dataclasses import replace

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure

from lib.chapter20.ism import BasketFactors, basket_value

# 動線長・注目率・買上個数・商品単価は固定し、立寄率と買上率だけを動かす
BASE_FACTORS = BasketFactors(20, 0.4, 0.5, 0.3, 1.5, 200)
RATE_GRID = np.linspace(0, 1, 101)


def plot_basket_value(stop_rate: float, purchase_rate: float) -> Figure:
    """立寄率を横、買上率を縦にした客単価の地図を返す。

    図の中の文字は英語にする。
    """
    stops, purchases = np.meshgrid(RATE_GRID, RATE_GRID)
    ceiling = basket_value(replace(BASE_FACTORS, stop_rate=1, purchase_rate=1))
    values = ceiling * stops * purchases
    value = basket_value(
        replace(BASE_FACTORS, stop_rate=stop_rate, purchase_rate=purchase_rate)
    )
    fig, ax = plt.subplots(figsize=(6, 4.5))
    image = ax.imshow(
        values,
        origin="lower",
        extent=(0, 1, 0, 1),
        cmap="viridis",
        vmin=0,
        vmax=ceiling,
    )
    fig.colorbar(image, ax=ax, label="Basket value (yen)")
    ax.contour(RATE_GRID, RATE_GRID, values, levels=[value], colors="white")
    ax.plot([stop_rate], [purchase_rate], marker="o", color="red")
    ax.set_xlabel("Stop rate")
    ax.set_ylabel("Purchase rate")
    ax.set_title(
        f"Stop {stop_rate:.1f} x buy {purchase_rate:.1f}: basket {value:.0f} yen"
    )
    fig.tight_layout()
    plt.close(fig)
    return fig
