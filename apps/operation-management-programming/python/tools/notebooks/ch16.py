"""第 16 章のノートブック（セルの並び）。"""

from nbformat.notebooknode import NotebookNode

from lib.chapter16.plot import plot_di_and_value
from tools.notebook_builder import code, markdown
from tools.notebooks.common import title
from tools.sliders import Interaction, IntRange, NotebookSpec

NAME = "ch16_tables_and_layout"

DI_AND_VALUE = Interaction(
    plot_di_and_value,
    {
        "p3_quantity": IntRange(0, 80, 10, "製品 P3 の運搬量"),
        "target_cost": IntRange(600, 1400, 100, "目標コスト"),
    },
)


def cells() -> list[NotebookNode]:
    """ノートブックのセルの並び。"""
    return [
        title(16, "表の集計と工場のレイアウト", "16-tables-and-layout"),
        code(
            """
# --- Parameters: ここの数字を書き換えます ---
p3_quantity = 20  # 製品 P3 の運搬量。0 から 80 まで
target_cost = 1000  # 製品の目標コスト。600 から 1400 まで
""",
            parameters=True,
        ),
        markdown("## フロムツーチャートと DI 分析"),
        code(
            """
from lib.chapter16.layout import di_analysis, from_to_chart, reverse_flow
from lib.chapter16.plot import EXAMPLE_POSITIONS, example_moves

order = ["receive", "cut", "drill", "weld", "paint", "ship"]
moves = example_moves(p3_quantity)
chart = from_to_chart(moves, order)
print(chart)
print("工程の順に逆らう運搬量:", reverse_flow(chart))
print(di_analysis(moves, EXAMPLE_POSITIONS))
"""
        ),
        markdown("## VE の対象"),
        code(
            """
from lib.chapter16.plot import EXAMPLE_COSTS, EXAMPLE_WEIGHTS
from lib.chapter16.ve import function_evaluation, ve_targets

print(ve_targets(function_evaluation(EXAMPLE_WEIGHTS, target_cost), EXAMPLE_COSTS))
"""
        ),
        markdown("## 図"),
        code(
            """
from lib.chapter16.plot import plot_di_and_value

display(plot_di_and_value(p3_quantity, target_cost))
"""
        ),
        markdown(
            "## スライダーで動かす\n\n"
            "製品 P3 の運搬量と目標コストを動かして、DI 分析の点と価値の棒を見ます。"
        ),
        DI_AND_VALUE.cell(),
        markdown(
            """
## 試してみよう

- 初期値（20、1000）では、DI の合計は 6550 で、右上にある切断 → 溶接（C-W）が最も大きい組です
- P3 の運搬量を 80 にすると、切断 → 溶接と溶接 → 塗装の点が上に動き、DI の合計が増えます
- 目標コストを 1200 にすると、価値が 1 を下回る機能は支える（support）と見た目（look）の 2 つに、1400 では見た目だけになります
"""
        ),
    ]


SPEC = NotebookSpec(cells, (DI_AND_VALUE,))
