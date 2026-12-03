"""第 13 章のノートブック（セルの並び）。"""

from nbformat.notebooknode import NotebookNode

from lib.chapter13.plot import plot_cross_ratio
from tools.notebook_builder import code, markdown
from tools.notebooks.common import title
from tools.sliders import FloatRange, Interaction, IntRange, NotebookSpec

NAME = "ch13_merchandise_budget"

CROSS_RATIO = Interaction(
    plot_cross_ratio,
    {
        "margin_percent": IntRange(10, 50, 5, "粗利益率（%）"),
        "turnover": FloatRange(0.5, 6.0, 0.5, "商品回転率（回／月）"),
    },
)


def cells() -> list[NotebookNode]:
    """ノートブックのセルの並び。"""
    return [
        title(13, "商品予算計画", "13-merchandise-budget"),
        code(
            """
# --- Parameters: ここの数字を書き換えます ---
margin_percent = 30  # 計画の粗利益率（%）。10 から 50 まで、5 刻み
turnover = 3.0  # 計画の商品回転率（1 か月の回数）。0.5 から 6.0 まで、0.5 刻み
""",
            parameters=True,
        ),
        markdown("## 部門別の指標"),
        code(
            """
from lib.chapter13.budget import department_indicators, load_departments

display(department_indicators(load_departments()).round(3))
"""
        ),
        markdown("## 月初在庫高と仕入高予算"),
        code(
            """
from lib.chapter13.budget import (
    basic_stock_method,
    percentage_variation_method,
    purchase_budget,
)

for month_sales in [80, 100, 150]:
    basic = basic_stock_method(month_sales, 300, 100)
    variation = percentage_variation_method(month_sales, 300, 100)
    print(f"当月売上 {month_sales}: 基準在庫法 {basic:.0f}、百分率変異法 {variation:.0f}")
print(f"仕入高予算: {purchase_budget(1000, 400, 300, markdown=50):.0f}")
"""
        ),
        markdown("## 図"),
        code(
            """
from lib.chapter13.plot import plot_cross_ratio

display(plot_cross_ratio(margin_percent, turnover))
"""
        ),
        markdown(
            "## スライダーで動かす\n\n"
            "粗利益率と商品回転率のつまみを動かして、計画の交差比率がどう変わるかを見ます。"
        ),
        CROSS_RATIO.cell(),
        markdown(
            """
## 試してみよう

- 初期値（粗利益率 30%、回転率 3.0）の交差比率は 0.90 で、dairy（0.80）より少し上です
- 粗利益率を 15% に下げても、回転率を 6.0 に上げれば、交差比率は同じ 0.90 です。同じ曲線の上は、同じ交差比率です
- bakery（交差比率 2.06）に並ぶには、粗利益率 40% なら、回転率をおよそ 5 回にする必要があります
"""
        ),
    ]


SPEC = NotebookSpec(cells, (CROSS_RATIO,))
