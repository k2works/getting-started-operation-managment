"""第 9 章のノートブック（セルの並び）。"""

from nbformat.notebooknode import NotebookNode

from lib.chapter09.plot import plot_forecast
from tools.notebook_builder import code, markdown
from tools.notebooks.common import title
from tools.sliders import FloatRange, Interaction, IntRange, NotebookSpec

NAME = "ch09_numpy_and_demand_forecast"

FORECAST = Interaction(
    plot_forecast,
    {
        "alpha": FloatRange(0.1, 0.9, 0.1, "平滑化定数 α"),
        "window": IntRange(2, 6, 1, "移動平均の期間（か月）"),
    },
)


def cells() -> list[NotebookNode]:
    """ノートブックのセルの並び。"""
    return [
        title(9, "NumPy と需要予測", "09-numpy-and-demand-forecast"),
        code(
            """
# --- Parameters: ここの数字を書き換えます ---
alpha = 0.3  # 平滑化定数 α。0.1 から 0.9 まで、0.1 刻み
window = 3   # 移動平均の期間（か月）。2 から 6 まで、1 刻み
""",
            parameters=True,
        ),
        markdown("## 製品 A の需要と、次の月の予測"),
        code(
            """
from lib.chapter09.forecast import (
    exponential_smoothing,
    linear_trend,
    load_demand,
    moving_average,
)

actual = load_demand("A")
print(f"実績（24 か月）: {actual.tolist()}")
next_ma = moving_average(actual.tolist(), window)[-1]
next_es = exponential_smoothing(actual.tolist(), alpha, actual[0])[-1]
print(f"移動平均（{window} か月）の 25 か月目の予測: {next_ma:.1f} 個")
print(f"指数平滑法（α = {alpha}）の 25 か月目の予測: {next_es:.1f} 個")
slope, intercept = linear_trend(actual.tolist())
print(f"最小二乗法の直線: 1 か月に {slope:.1f} 個ずつ増える")
"""
        ),
        markdown("## 図"),
        code(
            """
from lib.chapter09.plot import plot_forecast

display(plot_forecast(alpha, window))
"""
        ),
        markdown(
            "## スライダーで動かす\n\n"
            "平滑化定数 α と、移動平均の期間のつまみを動かします。題名の MAD "
            "（誤差の大きさの平均）が小さいほど、過去の実績によく当たっています。"
        ),
        FORECAST.cell(),
        markdown(
            """
## 試してみよう

- 初期値（α 0.3、期間 3）では、誤差は指数平滑法が 29.7 個、移動平均が 27.8 個です
- α を 0.1 にすると、指数平滑法の線は実績に遅れてついていき、誤差は 50 個を超えます
- α を 0.9 にすると、指数平滑法の線は前の月の実績とほぼ重なります
"""
        ),
    ]


SPEC = NotebookSpec(cells, (FORECAST,))
