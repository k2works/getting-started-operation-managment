"""第 7 章のノートブック（セルの並び）。"""

from nbformat.notebooknode import NotebookNode

from lib.chapter07.plot import plot_inventory_cost
from tools.notebook_builder import code, markdown
from tools.notebooks.common import title
from tools.sliders import Interaction, IntRange, NotebookSpec

NAME = "ch07_plotting_and_inventory"

INVENTORY_COST = Interaction(
    plot_inventory_cost,
    {
        "order_cost": IntRange(500, 8000, 500, "1 回の発注費（円）"),
        "holding_rate_percent": IntRange(10, 40, 2, "保管費用率（%）"),
    },
)


def cells() -> list[NotebookNode]:
    """ノートブックのセルの並び。"""
    return [
        title(7, "図の描き方と在庫の発注方式", "07-plotting-and-inventory"),
        code(
            """
# --- Parameters: ここの数字を書き換えます ---
order_cost = 2000          # 1 回の発注費（円）。500 から 8000 まで、500 刻み
holding_rate_percent = 24  # 保管費用率（%）。10 から 40 まで、2 刻み
""",
            parameters=True,
        ),
        markdown("## 年間の需要 1,200 個、単価 500 円の品目の、経済的発注量"),
        code(
            """
from lib.chapter07.inventory import eoq, reorder_point, total_inventory_cost

holding_cost = 500 * holding_rate_percent / 100
best = eoq(1200, order_cost, holding_cost)
print(f"経済的発注量: {best:.1f} 個")
cost = total_inventory_cost(1200, order_cost, holding_cost, best)
print(f"在庫費用: {cost:,.0f} 円")
# 1 日 5 個、調達期間 6 日、安全在庫 10 個
print(f"発注点: {reorder_point(5, 6, 10)} 個")
"""
        ),
        markdown("## 図"),
        code(
            """
from lib.chapter07.plot import plot_inventory_cost

display(plot_inventory_cost(order_cost, holding_rate_percent))
"""
        ),
        markdown(
            "## スライダーで動かす\n\n"
            "発注費と保管費用率のつまみを動かします。年間の需要と単価は、そのままです。"
        ),
        INVENTORY_COST.cell(),
        markdown(
            """
## 試してみよう

- 初期値（発注費 2,000 円、保管費用率 24%）では、経済的発注量は 200 個、在庫費用は 24,000 円です
- 発注費を 8,000 円（4 倍）にすると、経済的発注量は 400 個（2 倍）になります
- どの値でも、経済的発注量では、発注費の線と保管費の線が交わります
"""
        ),
    ]


SPEC = NotebookSpec(cells, (INVENTORY_COST,))
