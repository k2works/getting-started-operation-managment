"""第 1 章のノートブック（セルの並び）。"""

from nbformat.notebooknode import NotebookNode

from lib.chapter01.plot import plot_yield
from tools.notebook_builder import code, markdown
from tools.notebooks.common import title
from tools.sliders import Interaction, IntRange, NotebookSpec

NAME = "ch01_preparation_and_first_test"

YIELD = Interaction(
    plot_yield,
    {
        "output": IntRange(10, 200, 10, "製品（kg）"),
        "loss": IntRange(0, 100, 5, "ロス（kg）"),
    },
)


def cells() -> list[NotebookNode]:
    """ノートブックのセルの並び。"""
    return [
        title(1, "準備とはじめてのテスト", "01-preparation-and-first-test"),
        code(
            """
# --- Parameters: ここの数字を書き換えます ---
output = 90   # 製品の量（kg）。10 から 200 まで、10 刻み
loss = 30     # ロスの量（kg）。0 から 100 まで、5 刻み
""",
            parameters=True,
        ),
        markdown("## 生産性・歩留り・稼働率を求める"),
        code(
            """
from lib.chapter01.productivity import operating_rate, productivity, yield_rate

material = output + loss
print(f"投入した材料: {material} kg")
print(f"歩留り: {yield_rate(output, material):.1%}")
print(f"作業者 3 人の生産性: {productivity(output, 3)} kg/人")
print(f"稼働率（480 分のうち 420 分）: {operating_rate(420, 480):.1%}")
"""
        ),
        markdown("## 図"),
        code(
            """
from lib.chapter01.plot import plot_yield

display(plot_yield(output, loss))
"""
        ),
        markdown(
            "## スライダーで動かす\n\n"
            "製品とロスのつまみを動かします。左右の列の高さは、いつも同じになります"
            "（材料 = 製品 + ロス）。"
        ),
        YIELD.cell(),
        markdown(
            """
## 試してみよう

- 初期値（製品 90 kg、ロス 30 kg）では、材料は 120 kg で、歩留りは 75.0% です
- ロスを 0 kg にすると、歩留りは 100.0% になります。これより大きくはなりません
- 製品を 200 kg、ロスを 50 kg にすると、歩留りは 80.0% です。製品の量が増えても、
  ロスの割合が増えれば、歩留りは下がります
"""
        ),
    ]


SPEC = NotebookSpec(cells, (YIELD,))
