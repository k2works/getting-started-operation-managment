"""第 20 章のノートブック（セルの並び）。"""

from nbformat.notebooknode import NotebookNode

from lib.chapter20.plot import plot_basket_value
from tools.notebook_builder import code, markdown
from tools.notebooks.common import title
from tools.sliders import FloatRange, Interaction, NotebookSpec

NAME = "ch20_store_review"

BASKET_VALUE = Interaction(
    plot_basket_value,
    {
        "stop_rate": FloatRange(0.1, 0.9, 0.1, "立寄率"),
        "purchase_rate": FloatRange(0.1, 0.9, 0.1, "買上率"),
    },
)


def cells() -> list[NotebookNode]:
    """ノートブックのセルの並び。"""
    return [
        title(20, "店舗と立地の復習", "20-store-review"),
        code(
            """
# --- Parameters: ここの数字を書き換えます ---
stop_rate = 0.4  # 立寄率。0.1 から 0.9 まで
purchase_rate = 0.3  # 買上率。0.1 から 0.9 まで
""",
            parameters=True,
        ),
        markdown("## 客単価の 6 つの要素"),
        code(
            """
from lib.chapter20.ism import BasketFactors, basket_value, sensitivity

factors = BasketFactors(20, stop_rate, 0.5, purchase_rate, 1.5, 200)
print("客単価（円）:", basket_value(factors))
print("立寄率を 0.1 上げたときの増分:", sensitivity(factors, "stop_rate", 0.1))
print("買上率を 0.1 上げたときの増分:", sensitivity(factors, "purchase_rate", 0.1))
"""
        ),
        markdown("## 陳列の高さとフェイス"),
        code(
            """
from lib.chapter20.display import allocate_facings, display_zone

print([display_zone(h) for h in (50, 100, 160)])
print(allocate_facings({"tea": 500, "coffee": 300, "cocoa": 200}, total=12))
"""
        ),
        markdown("## 図"),
        code(
            """
from lib.chapter20.plot import plot_basket_value

display(plot_basket_value(stop_rate, purchase_rate))
"""
        ),
        markdown(
            "## スライダーで動かす\n\n"
            "立寄率と買上率を動かして、客単価がどう変わるかを見ます。"
        ),
        BASKET_VALUE.cell(),
        markdown(
            """
## 試してみよう

- 初期値（0.4、0.3）では、客単価は 360 円です
- 立寄率を 0.8 にすると、客単価は 2 倍の 720 円になります
- 白い線は、今と同じ客単価になる組み合わせです。片方を下げても、もう片方を上げれば同じ客単価に戻ります
"""
        ),
    ]


SPEC = NotebookSpec(cells, (BASKET_VALUE,))
