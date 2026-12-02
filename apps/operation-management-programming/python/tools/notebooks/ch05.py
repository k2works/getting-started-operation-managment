"""第 5 章のノートブック（セルの並び）。"""

from nbformat.notebooknode import NotebookNode

from lib.chapter05.plot import plot_line_balance
from tools.notebook_builder import code, markdown
from tools.notebooks.common import title
from tools.sliders import Interaction, IntRange, NotebookSpec

NAME = "ch05_control_flow_and_line_balancing"

LINE_BALANCE = Interaction(
    plot_line_balance,
    {"cycle": IntRange(30, 150, 5, "サイクルタイム（秒）")},
)


def cells() -> list[NotebookNode]:
    """ノートブックのセルの並び。"""
    return [
        title(
            5, "制御フローとラインバランシング", "05-control-flow-and-line-balancing"
        ),
        code(
            """
# --- Parameters: ここの数字を書き換えます ---
cycle = 60   # サイクルタイム（秒）。30 から 150 まで、5 刻み
""",
            parameters=True,
        ),
        markdown("## 作業を工程に割り付ける"),
        code(
            """
from lib.chapter05.line_balancing import (
    assign_stations,
    balance_loss_rate,
    minimum_stations,
)
from lib.chapter05.plot import LINE_PREDECESSORS, LINE_TIMES

stations = assign_stations(LINE_TIMES, LINE_PREDECESSORS, cycle)
for number, station in enumerate(stations, start=1):
    print(f"工程 {number}: {station}")
times = list(LINE_TIMES.values())
print(f"最小の工程の数: {minimum_stations(times, cycle)}")
print(f"バランスロス率: {balance_loss_rate(times, len(stations), cycle):.1%}")
"""
        ),
        markdown("## 図"),
        code(
            """
from lib.chapter05.plot import plot_line_balance

display(plot_line_balance(cycle))
"""
        ),
        markdown(
            "## スライダーで動かす\n\n"
            "サイクルタイムのつまみを動かします。最小は、いちばん長い作業の 30 秒です。"
        ),
        LINE_BALANCE.cell(),
        markdown(
            """
## 試してみよう

- 初期値（60 秒）では、3 つの工程になり、編成効率は 83.3% です
- 75 秒にすると、2 つの工程にちょうど収まり、編成効率は 100.0% になります
- 90 秒にすると、工程は 2 つのままで、編成効率は 83.3% に下がります。
  工程の数が減らないまま、サイクルタイムだけが延びるからです
- 30 秒にすると、作業 1 つずつの 6 つの工程になり、編成効率は 83.3% です
"""
        ),
    ]


SPEC = NotebookSpec(cells, (LINE_BALANCE,))
