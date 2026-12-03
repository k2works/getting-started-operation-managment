"""第 8 章のノートブック（セルの並び）。"""

from nbformat.notebooknode import NotebookNode

from lib.chapter08.plot import plot_inventory_simulation
from tools.notebook_builder import code, markdown
from tools.notebooks.common import title
from tools.sliders import Interaction, IntRange, NotebookSpec

NAME = "ch08_random_and_safety_stock"

INVENTORY_SIMULATION = Interaction(
    plot_inventory_simulation,
    {
        "service_percent": IntRange(50, 99, 1, "サービス率（%）"),
        "seed": IntRange(1, 20, 1, "乱数の種"),
    },
)


def cells() -> list[NotebookNode]:
    """ノートブックのセルの並び。"""
    return [
        title(8, "乱数と安全在庫", "08-random-and-safety-stock"),
        code(
            """
# --- Parameters: ここの数字を書き換えます ---
service_percent = 95  # サービス率（%）。50 から 99 まで、1 刻み
seed = 4              # 乱数の種。1 から 20 まで、1 刻み
""",
            parameters=True,
        ),
        markdown("## 安全在庫と、ワークサンプリングの観測回数"),
        code(
            """
from lib.chapter08.safety_stock import safety_factor, safety_stock
from lib.chapter08.work_sampling import required_observations

level = service_percent / 100
print(f"安全係数: {safety_factor(level):.3f}")
# 1 日の需要の標準偏差 8 個、調達期間 4 日
print(f"安全在庫: {safety_stock(level, 8, 4)} 個")
# 比率 20%、誤差 ±2%、信頼度 95%
print(f"ワークサンプリングの観測回数: {required_observations(0.2, 0.02)} 回")
"""
        ),
        markdown("## 図"),
        code(
            """
from lib.chapter08.plot import plot_inventory_simulation

display(plot_inventory_simulation(service_percent, seed))
"""
        ),
        markdown(
            "## スライダーで動かす\n\n"
            "サービス率と乱数の種のつまみを動かします。種を変えると、"
            "同じ平均と標準偏差の、別の 90 日の需要になります。"
        ),
        INVENTORY_SIMULATION.cell(),
        markdown(
            """
## 試してみよう

- 初期値（サービス率 95%、種 4）では、安全在庫は 27 個で、売り逃しは 0 個です
- 種 4 のまま、サービス率を 50% にすると、安全在庫は 0 個になり、64 個を売り逃します
- サービス率を 99% にすると、安全在庫は 38 個です。売り逃しは 0 個のままで、
  在庫の線は全体に上がります
"""
        ),
    ]


SPEC = NotebookSpec(cells, (INVENTORY_SIMULATION,))
