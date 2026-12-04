"""第 19 章のノートブック（セルの並び）。"""

from nbformat.notebooknode import NotebookNode

from lib.chapter19.plot import plot_routes
from tools.notebook_builder import code, markdown
from tools.notebooks.common import title
from tools.sliders import Interaction, IntRange, NotebookSpec

NAME = "ch19_combinations_and_delivery"

ROUTES = Interaction(
    plot_routes,
    {"capacity": IntRange(6, 22, 2, "トラックの積載量（ケース）")},
)


def cells() -> list[NotebookNode]:
    """ノートブックのセルの並び。"""
    return [
        title(19, "組合せと配送のルート", "19-combinations-and-delivery"),
        code(
            """
# --- Parameters: ここの数字を書き換えます ---
capacity = 10  # トラックの積載量（ケース）。6 から 22 まで
""",
            parameters=True,
        ),
        markdown("## セービング法"),
        code(
            """
from lib.chapter19.plot import EXAMPLE_DEMANDS, EXAMPLE_DEPOT, EXAMPLE_STORES
from lib.chapter19.routing import route_length, savings, savings_routes

for saving, i, j in savings(EXAMPLE_DEPOT, EXAMPLE_STORES)[:5]:
    print(i, j, round(saving, 2))
routes = savings_routes(EXAMPLE_DEPOT, EXAMPLE_STORES, EXAMPLE_DEMANDS, capacity)
for route in routes:
    print(route, round(route_length(EXAMPLE_DEPOT, EXAMPLE_STORES, route), 1))
"""
        ),
        markdown("## トラックの指標と、DC と TC"),
        code(
            """
from lib.chapter19.logistics import (
    dc_tc_tradeoff,
    load_factor,
    loaded_ratio,
    working_ratio,
)

print(loaded_ratio(150, 200), working_ratio(27, 30), load_factor(3.2, 4))
print(dc_tc_tradeoff(100, 5, 2, supplier_days=2, delivery_days=1))
"""
        ),
        markdown("## 図"),
        code(
            """
from lib.chapter19.plot import plot_routes

display(plot_routes(capacity))
"""
        ),
        markdown(
            "## スライダーで動かす\n\n"
            "トラックの積載量を動かして、ルートの数と距離の合計を見ます。"
        ),
        ROUTES.cell(),
        markdown(
            """
## 試してみよう

- 初期値（10 ケース）では、ルートは 3 本で、距離の合計は 61.5 km です
- 14 にすると、A・B・C・D を 1 本で回れるようになり、52.9 km に縮みます
- 22 にすると、全部の店を 1 本で回り、48.0 km です。店ごとに往復すると 88.0 km です
"""
        ),
    ]


SPEC = NotebookSpec(cells, (ROUTES,))
