"""第 17 章のノートブック（セルの並び）。"""

from nbformat.notebooknode import NotebookNode

from lib.chapter17.plot import plot_time_losses
from tools.notebook_builder import code, markdown
from tools.notebooks.common import title
from tools.sliders import Interaction, IntRange, NotebookSpec

NAME = "ch17_equipment_and_review"

TIME_LOSSES = Interaction(
    plot_time_losses,
    {
        "downtime": IntRange(0, 120, 10, "停止時間（分）"),
        "good": IntRange(540, 720, 36, "良品の数"),
    },
)


def cells() -> list[NotebookNode]:
    """ノートブックのセルの並び。"""
    return [
        title(17, "設備の効率と信頼性", "17-equipment-and-review"),
        code(
            """
# --- Parameters: ここの数字を書き換えます ---
downtime = 60  # 1 日の停止時間（分）。0 から 120 まで
good = 684  # 加工した 720 個のうちの良品の数。540 から 720 まで
""",
            parameters=True,
        ),
        markdown("## 設備総合効率"),
        code(
            """
from lib.chapter17.effectiveness import (
    overall_equipment_effectiveness,
    time_breakdown,
)
from lib.chapter17.plot import CYCLE_TIME, LOADING_TIME, PROCESSED

day = (LOADING_TIME, downtime, CYCLE_TIME, PROCESSED, good)
print(time_breakdown(*day))
print("設備総合効率:", round(overall_equipment_effectiveness(*day), 4))
"""
        ),
        markdown("## MTBF、MTTR、可用率"),
        code(
            """
from lib.chapter17.reliability import availability, failure_intensity, mtbf, mttr

up, repair = mtbf(900, 3), mttr(60, 3)
print("MTBF:", up, "MTTR:", repair, "可用率:", round(availability(up, repair), 4))
print("故障強度率（%）:", failure_intensity(12, 480) * 100)
"""
        ),
        markdown("## 図"),
        code(
            """
from lib.chapter17.plot import plot_time_losses

display(plot_time_losses(downtime, good))
"""
        ),
        markdown(
            "## スライダーで動かす\n\n"
            "停止時間と良品の数を動かして、どのロスで時間が削られるかを見ます。"
        ),
        TIME_LOSSES.cell(),
        markdown(
            """
## 試してみよう

- 初期値（60 分、684 個）では、設備総合効率は 71.2% です
- 停止時間を 0 にすると、性能のロスが 120 分に増えます。止まらなくても、遅く動けば効率は上がりません
- 停止時間を 120 にすると、性能稼働率は 1 になり、停止のロスだけが残ります
"""
        ),
    ]


SPEC = NotebookSpec(cells, (TIME_LOSSES,))
