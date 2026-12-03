"""第 14 章のノートブック（セルの並び）。"""

from nbformat.notebooknode import NotebookNode

from lib.chapter14.plot import plot_network
from tools.notebook_builder import code, markdown
from tools.notebooks.common import title
from tools.sliders import Interaction, IntRange, NotebookSpec

NAME = "ch14_graph_and_pert"

NETWORK = Interaction(
    plot_network,
    {"c_duration": IntRange(1, 8, 1, "作業 C の所要時間（日）")},
)


def cells() -> list[NotebookNode]:
    """ノートブックのセルの並び。"""
    return [
        title(14, "グラフと PERT", "14-graph-and-pert"),
        code(
            """
# --- Parameters: ここの数字を書き換えます ---
c_duration = 4  # 作業 C の所要時間（日）。1 から 8 まで
target = 8  # CPM で縮める目標の日数
""",
            parameters=True,
        ),
        markdown("## 結合点時刻と余裕"),
        code(
            """
from lib.chapter14.pert import (
    Activity,
    critical_path,
    earliest_times,
    latest_times,
    total_floats,
)
from lib.chapter14.plot import EXAMPLE

plan = EXAMPLE | {"C": Activity(2, 4, c_duration)}
print("最早結合点時刻:", earliest_times(plan))
print("最遅結合点時刻:", latest_times(plan))
print("余裕:", total_floats(plan))
print("クリティカルパス:", critical_path(plan))
"""
        ),
        markdown("## CPM で期間を縮める"),
        code(
            """
from lib.chapter14.crash import Crash, crash_schedule

crashes = {
    "A": Crash(2, 30),
    "B": Crash(3, 50),
    "C": Crash(3, 25),
    "D": Crash(2, 40),
    "E": Crash(1, 60),
    "F": Crash(3, 10),
}
shortened, cost = crash_schedule(EXAMPLE, crashes, target)
print({name: a.duration for name, a in shortened.items()}, f"費用 {cost}")
"""
        ),
        markdown("## 図"),
        code(
            """
from lib.chapter14.plot import plot_network

display(plot_network(c_duration))
"""
        ),
        markdown(
            "## スライダーで動かす\n\n"
            "作業 C の所要時間のつまみを動かして、クリティカルパスが変わる所を見ます。"
        ),
        NETWORK.cell(),
        markdown(
            """
## 試してみよう

- 初期値（C 4 日）では、全体は 10 日で、クリティカルパスは B-D-E です
- C を 5 日にすると、A-C-E も 10 日になり、クリティカルパスが 2 本になります
- C を 6 日以上にすると、A-C-E だけがクリティカルパスになり、全体が延びます
"""
        ),
    ]


SPEC = NotebookSpec(cells, (NETWORK,))
