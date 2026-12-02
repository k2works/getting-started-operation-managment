"""第 4 章のノートブック（セルの並び）。"""

from nbformat.notebooknode import NotebookNode

from lib.chapter04.plot import plot_standard_time
from tools.notebook_builder import code, markdown
from tools.notebooks.common import title
from tools.sliders import Interaction, IntRange, NotebookSpec

NAME = "ch04_functions_and_standard_time"

STANDARD_TIME = Interaction(
    plot_standard_time,
    {
        "rating_percent": IntRange(70, 130, 5, "レイティング係数"),
        "allowance_percent": IntRange(0, 50, 5, "余裕率（%）"),
    },
)


def cells() -> list[NotebookNode]:
    """ノートブックのセルの並び。"""
    return [
        title(4, "関数と標準時間", "04-functions-and-standard-time"),
        code(
            """
# --- Parameters: ここの数字を書き換えます ---
rating_percent = 120    # レイティング係数。70 から 130 まで、5 刻み
allowance_percent = 20  # 余裕率（%）。0 から 50 まで、5 刻み
""",
            parameters=True,
        ),
        markdown("## 観測時間 50 秒の作業の、標準時間を求める"),
        code(
            """
from lib.chapter04.handling import average_activity_index
from lib.chapter04.standard_time import normal_time, standard_time

rate = allowance_percent / 100
print(f"正味時間: {normal_time(50, rating_percent):.1f} 秒")
print(f"外掛け法: {standard_time(50, rating_percent, rate):.1f} 秒")
internal = standard_time(50, rating_percent, rate, method="internal")
print(f"内掛け法: {internal:.1f} 秒")
print(f"平均活性示数（0, 2, 2, 4）: {average_activity_index([0, 2, 2, 4])}")
"""
        ),
        markdown("## 図"),
        code(
            """
from lib.chapter04.plot import plot_standard_time

display(plot_standard_time(rating_percent, allowance_percent))
"""
        ),
        markdown(
            "## スライダーで動かす\n\n"
            "レイティング係数と余裕率のつまみを動かします。観測時間は 50 秒のままです。"
        ),
        STANDARD_TIME.cell(),
        markdown(
            """
## 試してみよう

- 初期値（レイティング係数 120、余裕率 20%）では、外掛け法 72.0 秒、内掛け法 75.0 秒です
- 余裕率を 0% にすると、2 本の棒は同じ高さ（正味時間 60.0 秒）になります
- 余裕率を 50% にすると、外掛け法は 90.0 秒、内掛け法は 120.0 秒です。余裕率が大きいほど、
  2 つの方式の差が開きます
"""
        ),
    ]


SPEC = NotebookSpec(cells, (STANDARD_TIME,))
