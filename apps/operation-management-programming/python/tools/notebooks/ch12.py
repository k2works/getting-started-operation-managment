"""第 12 章のノートブック（セルの並び）。"""

from nbformat.notebooknode import NotebookNode

from lib.chapter12.plot import plot_rules
from tools.notebook_builder import code, markdown
from tools.notebooks.common import title
from tools.sliders import Interaction, IntRange, NotebookSpec

NAME = "ch12_basket_and_rfm_analysis"

RULES = Interaction(
    plot_rules,
    {"min_support_percent": IntRange(1, 20, 1, "最小支持度（%）")},
)


def cells() -> list[NotebookNode]:
    """ノートブックのセルの並び。"""
    return [
        title(12, "バスケット分析と RFM 分析", "12-basket-and-rfm-analysis"),
        code(
            """
# --- Parameters: ここの数字を書き換えます ---
min_support_percent = 5  # 最小支持度（%）。1 から 20 まで、1 刻み
levels = 3  # RFM の段階の数。2 から 30 まで
""",
            parameters=True,
        ),
        markdown("## バスケット分析"),
        code(
            """
from lib.chapter11.pos import load_pos
from lib.chapter12.basket import association_rules, basket_table

pos = load_pos()
baskets = basket_table(pos)
display(association_rules(baskets, min_support_percent / 100).round(3))
"""
        ),
        markdown("## RFM 分析"),
        code(
            """
from lib.chapter12.rfm import rfm_scores, rfm_table

table = rfm_table(pos, today="2025-12-01")
scores = rfm_scores(table, levels)
display(table.join(scores).sort_values(["R", "F", "M"], ascending=False))
"""
        ),
        markdown("## 図"),
        code(
            """
from lib.chapter12.plot import plot_rules

display(plot_rules(min_support_percent))
"""
        ),
        markdown(
            "## スライダーで動かす\n\n"
            "最小支持度のつまみを動かして、残る品目の組がどう変わるかを見ます。"
        ),
        RULES.cell(),
        markdown(
            """
## 試してみよう

- 初期値（5%）では、22 組が残り、リフト値が 1 より大きいのは 6 組です
- 最小支持度を 10% に上げると、coffee と donut、bread と milk の 4 組（向きが 2 つずつ）だけが残ります
- 最小支持度を 1% に下げると、cookie と donut のように、数回しか一緒に買われていない組のリフト値も 1 を超えて見えます
"""
        ),
    ]


SPEC = NotebookSpec(cells, (RULES,))
