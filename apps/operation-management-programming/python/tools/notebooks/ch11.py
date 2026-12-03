"""第 11 章のノートブック（セルの並び）。"""

from nbformat.notebooknode import NotebookNode

from lib.chapter11.plot import plot_pareto
from tools.notebook_builder import code, markdown
from tools.notebooks.common import title
from tools.sliders import Interaction, IntRange, NotebookSpec

NAME = "ch11_pandas_and_abc_analysis"

PARETO = Interaction(
    plot_pareto,
    {
        "a_percent": IntRange(50, 80, 5, "A の境界（%）"),
        "b_percent": IntRange(85, 95, 5, "B の境界（%）"),
    },
)


def cells() -> list[NotebookNode]:
    """ノートブックのセルの並び。"""
    return [
        title(11, "pandas と ABC 分析", "11-pandas-and-abc-analysis"),
        code(
            """
# --- Parameters: ここの数字を書き換えます ---
a_percent = 70  # A の境界（累積構成比、%）。50 から 80 まで、5 刻み
b_percent = 90  # B の境界（累積構成比、%）。85 から 95 まで、5 刻み
""",
            parameters=True,
        ),
        markdown("## 品目別の売上の ABC 分析と PI 値"),
        code(
            """
from lib.chapter11.pos import abc_classify, item_sales, load_pos, pi_value

pos = load_pos()
table = abc_classify(item_sales(pos), a_percent / 100, b_percent / 100)
display(table.round(3))
print(f"客数（レシートの数）: {pos['receipt'].nunique()} 人")
display(pi_value(pos).round(1).sort_values(ascending=False))
"""
        ),
        markdown("## 図"),
        code(
            """
from lib.chapter11.plot import plot_pareto

display(plot_pareto(a_percent, b_percent))
"""
        ),
        markdown(
            "## スライダーで動かす\n\n"
            "A と B の境界のつまみを動かして、品目の区分がどう変わるかを見ます。"
        ),
        PARETO.cell(),
        markdown(
            """
## 試してみよう

- 初期値（A 70%、B 90%）では、A は 4 品目、B は 4 品目、C は 2 品目です
- A の境界を 50% にすると、A は milk と bread の 2 品目だけになり、C は 3 品目に増えます
- donut の累積構成比は 70.2% です。A の境界を 70% から 75% に上げると、donut が A に入ります
"""
        ),
    ]


SPEC = NotebookSpec(cells, (PARETO,))
