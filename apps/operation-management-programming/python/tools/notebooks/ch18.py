"""第 18 章のノートブック（セルの並び）。"""

from nbformat.notebooknode import NotebookNode

from lib.chapter18.plot import plot_trade_area
from tools.notebook_builder import code, markdown
from tools.notebooks.common import title
from tools.sliders import Interaction, IntRange, NotebookSpec

NAME = "ch18_grids_and_trade_area"

TRADE_AREA = Interaction(
    plot_trade_area,
    {
        "pop_a": IntRange(50, 400, 50, "A の人口（千人）"),
        "distance": IntRange(5, 25, 5, "2 つの都市の距離（km）"),
    },
)


def cells() -> list[NotebookNode]:
    """ノートブックのセルの並び。"""
    return [
        title(18, "格子の計算と商圏", "18-grids-and-trade-area"),
        code(
            """
# --- Parameters: ここの数字を書き換えます ---
pop_a = 400  # A の人口（千人）。50 から 400 まで。B は 100
distance = 15  # 2 つの都市の距離（km）。5 から 25 まで
""",
            parameters=True,
        ),
        markdown("## ライリーの法則と商圏分岐点"),
        code(
            """
from lib.chapter18.trade_area import breaking_point, reilly_ratio

print("中間の町で A と B が引き付ける量の比:", reilly_ratio(400, 100, 20, 10))
print("A から分岐点までの距離（km）:", breaking_point(pop_a, 100, distance))
"""
        ),
        markdown("## 建ぺい率・容積率と面積の基準"),
        code(
            """
from lib.chapter18.zoning import (
    building_coverage_ratio,
    fits_zoning,
    floor_area_ratio,
    needs_large_store_notice,
)

print(building_coverage_ratio(120, 200), floor_area_ratio(360, 200))
print(fits_zoning(120, 360, 200, coverage_limit=0.6, far_limit=2.0))
print(needs_large_store_notice(1500))
"""
        ),
        markdown("## 図"),
        code(
            """
from lib.chapter18.plot import plot_trade_area

display(plot_trade_area(pop_a, distance))
"""
        ),
        markdown(
            "## スライダーで動かす\n\n"
            "A の人口と 2 つの都市の距離を動かして、商圏の境目がどう動くかを見ます。"
        ),
        TRADE_AREA.cell(),
        markdown(
            """
## 試してみよう

- 初期値（400 千人、15 km）では、分岐点は A から 10 km で、境目は B を囲む円になります
- A の人口を 100 にすると、2 つの都市の人口が同じになり、境目は真ん中の縦の直線になります
- 距離を変えても、分岐点は都市の間の距離の同じ割合（初期値なら 3 分の 2）の所にあります
"""
        ),
    ]


SPEC = NotebookSpec(cells, (TRADE_AREA,))
