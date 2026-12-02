"""第 6 章のノートブック（セルの並び）。"""

from nbformat.notebooknode import NotebookNode

from tools.notebook_builder import code, markdown
from tools.notebooks.common import title
from tools.sliders import NotebookSpec

NAME = "ch06_modules_and_mrp"


def cells() -> list[NotebookNode]:
    """ノートブックのセルの並び。"""
    return [
        title(6, "モジュールと MRP", "06-modules-and-mrp"),
        code(
            """
# --- Parameters: ここの数字を書き換えます ---
demand = [0, 0, 10, 20]   # 製品 X（棚）の、期ごとの需要（個）
c_lot_size = 100          # 部品 C（金具）のロット（個）
""",
            parameters=True,
        ),
        markdown("## 部品表を展開して、計画を立てる"),
        code(
            """
from lib.chapter06.bom import BomLine, MrpError, summarize_bom
from lib.chapter06.mrp import Item, plan

shelf = [
    BomLine("X", "A", 2),
    BomLine("X", "B", 1),
    BomLine("X", "C", 4),
    BomLine("A", "C", 2),
]
items = {
    "X": Item("X", lead_time=1),
    "A": Item("A", lead_time=1, on_hand=30),
    "B": Item("B", lead_time=1, lot_size=25, on_hand=5),
    "C": Item("C", lead_time=1, lot_size=c_lot_size, on_hand=50),
}
print(f"製品 1 個に要る数: {summarize_bom(shelf, 'X')}")
try:
    for name, record in plan(items, shelf, "X", demand).items():
        print(f"{name}: 総所要量 {record.gross} 計画発注 {record.releases}")
except MrpError as error:
    print(f"計画できません: {error}")
"""
        ),
        markdown(
            """
## 試してみよう

- 初期値では、部品 C の総所要量は [0, 100, 80, 0] で、2 期目の 100 のうち 60 は部品 A の発注から来ます
- `c_lot_size` を 10 にすると、部品 C の計画発注は [50, 80, 0, 0] になり、余りが減ります
- `demand` を `[0, 10, 0, 0]` にすると、「計画できません」と表示されます。
  部品の発注が、最初の期より前に要るからです
"""
        ),
    ]


SPEC = NotebookSpec(cells)
