"""値入率の図。左に売価の内訳、右に売価値入率と原価値入率の換算の曲線を描く。"""

import matplotlib.pyplot as plt
from matplotlib.figure import Figure

from lib.chapter02.markup import (
    markup_on_cost,
    markup_on_price,
    price_from_cost,
    to_markup_on_cost,
)

_STEPS = 90


def plot_markup(cost: int, markup_percent: int) -> Figure:
    """原価と売価値入率（パーセント）から、売価の内訳と換算の曲線の図を返す。

    点は、切り上げた売価から求めた値入率に置く。図の中の文字は英語にする。
    """
    price = price_from_cost(cost, markup_percent)
    on_price = markup_on_price(price, cost)
    on_cost = markup_on_cost(price, cost)
    fig, (left, right) = plt.subplots(1, 2, figsize=(9, 4))
    left.bar(0, cost, label="Cost", color="tab:blue")
    left.bar(0, price - cost, bottom=cost, label="Markup", color="tab:orange")
    left.set_xticks([0], ["Price"])
    left.set_ylabel("yen")
    left.set_title(f"Price {price:,} yen")
    left.legend(loc="lower center")
    xs = [i / 100 for i in range(_STEPS + 1)]
    right.plot(xs, [to_markup_on_cost(x) for x in xs], color="tab:gray")
    right.plot([on_price], [on_cost], "o", color="tab:red")
    right.set_xlabel("markup on price")
    right.set_ylabel("markup on cost")
    right.set_title(f"On price {on_price:.1%} = on cost {on_cost:.1%}")
    fig.tight_layout()
    plt.close(fig)
    return fig
