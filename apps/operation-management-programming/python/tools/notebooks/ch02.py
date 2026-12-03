"""第 2 章のノートブック（セルの並び）。"""

from nbformat.notebooknode import NotebookNode

from lib.chapter02.plot import plot_markup
from tools.notebook_builder import code, markdown
from tools.notebooks.common import title
from tools.sliders import Interaction, IntRange, NotebookSpec

NAME = "ch02_data_types_and_markup"

MARKUP = Interaction(
    plot_markup,
    {
        "cost": IntRange(100, 2_000, 100, "原価（円）"),
        "markup_percent": IntRange(0, 80, 5, "売価値入率（%）"),
    },
)


def cells() -> list[NotebookNode]:
    """ノートブックのセルの並び。"""
    return [
        title(2, "型と変数、値入率", "02-data-types-and-markup"),
        code(
            """
# --- Parameters: ここの数字を書き換えます ---
cost = 700            # 原価（円）。100 から 2,000 まで、100 刻み
markup_percent = 30   # 売価値入率（%）。0 から 80 まで、5 刻み
""",
            parameters=True,
        ),
        markdown("## 売価と 2 つの値入率を求める"),
        code(
            """
from lib.chapter02.markup import markup_on_cost, markup_on_price, price_from_cost

price = price_from_cost(cost, markup_percent)
print(f"売価: {price:,} 円（値入額 {price - cost:,} 円）")
print(f"売価値入率: {markup_on_price(price, cost):.1%}")
print(f"原価値入率: {markup_on_cost(price, cost):.1%}")
added = cost * (100 + markup_percent) // 100
print(f"原価に {markup_percent}% を足した値: {added:,} 円")
"""
        ),
        markdown("## 図"),
        code(
            """
from lib.chapter02.plot import plot_markup

display(plot_markup(cost, markup_percent))
"""
        ),
        markdown(
            "## スライダーで動かす\n\n"
            "原価と売価値入率のつまみを動かします。右の図の点は、"
            "切り上げた売価から求めた値入率の位置です。"
        ),
        MARKUP.cell(),
        markdown(
            """
## 試してみよう

- 初期値（原価 700 円、売価値入率 30%）では、売価は 1,000 円、原価値入率は 42.9% です
- 売価値入率を 50% にすると、原価値入率は 100.0% になります。売価は原価の 2 倍です
- 売価値入率を 80% にすると、原価値入率は 400.0% です。売価値入率が大きいほど、
  2 つの率の差が開きます
"""
        ),
    ]


SPEC = NotebookSpec(cells, (MARKUP,))
