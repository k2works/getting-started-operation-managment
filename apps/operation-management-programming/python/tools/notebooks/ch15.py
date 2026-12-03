"""第 15 章のノートブック（セルの並び）。"""

from nbformat.notebooknode import NotebookNode

from lib.chapter15.plot import plot_gantt
from tools.notebook_builder import code, markdown
from tools.notebooks.common import title
from tools.sliders import Interaction, IntRange, NotebookSpec

NAME = "ch15_sorting_and_scheduling"

GANTT = Interaction(
    plot_gantt,
    {"e_first": IntRange(1, 9, 1, "仕事 E の前の機械の時間")},
)


def cells() -> list[NotebookNode]:
    """ノートブックのセルの並び。"""
    return [
        title(15, "並べ替えと日程計画", "15-sorting-and-scheduling"),
        code(
            """
# --- Parameters: ここの数字を書き換えます ---
e_first = 2  # 仕事 E の前の機械の時間。1 から 9 まで
""",
            parameters=True,
        ),
        markdown("## ジョンソン法"),
        code(
            """
from lib.chapter15.plot import EXAMPLE_JOBS
from lib.chapter15.scheduling import johnson_order, makespan

jobs = EXAMPLE_JOBS | {"E": (e_first, EXAMPLE_JOBS["E"][1])}
order = johnson_order(jobs)
print("ジョンソン法の順:", order, "総所要時間:", makespan(order, jobs))
print("元の順:", sorted(jobs), "総所要時間:", makespan(sorted(jobs), jobs))
"""
        ),
        markdown("## フォワードとバックワード、余力"),
        code(
            """
from lib.chapter15.scheduling import (
    backward_schedule,
    forward_schedule,
    spare_capacity,
)

print(forward_schedule([3, 2, 4], start=10))
print(backward_schedule([3, 2, 4], due=20))
print(spare_capacity({"cut": 30, "weld": 45, "paint": 40}, capacity=40))
"""
        ),
        markdown("## 図"),
        code(
            """
from lib.chapter15.plot import plot_gantt

display(plot_gantt(e_first))
"""
        ),
        markdown(
            "## スライダーで動かす\n\n"
            "仕事 E の前の機械の時間を動かして、ジョンソン法の順序が変わる所を見ます。"
        ),
        GANTT.cell(),
        markdown(
            """
## 試してみよう

- 初期値（2）では、ジョンソン法の順は EACDB で、総所要時間は元の順の 30 から 25 に縮みます
- 4 にすると、E は後の機械の時間（3）より長くなり、後ろの組に移って ACDEB になります
- 9 にすると、元の順でも 31 になり、ジョンソン法の順は 30 です
"""
        ),
    ]


SPEC = NotebookSpec(cells, (GANTT,))
