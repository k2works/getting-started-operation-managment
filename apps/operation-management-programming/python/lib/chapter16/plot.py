"""DI 分析の散布図と、VE の機能ごとの価値の棒グラフを左右に並べる。"""

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.figure import Figure

from lib.chapter16.layout import di_analysis
from lib.chapter16.ve import function_evaluation, ve_targets

# 例の工場。製品ごとの工程の経路と運搬量（P3 の運搬量は引数で差し替える）
EXAMPLE_ROUTES = {
    "P1": (["receive", "cut", "weld", "paint", "ship"], 40),
    "P2": (["receive", "cut", "drill", "weld", "ship"], 30),
    "P3": (["receive", "drill", "cut", "weld", "paint", "ship"], 20),
}
# 部門の位置（いまの配置。直線の上の距離）。図では頭文字（R・C・D・P・W・S）で示す
EXAMPLE_POSITIONS = {
    "receive": 0,
    "cut": 10,
    "drill": 20,
    "paint": 30,
    "weld": 40,
    "ship": 55,
}
# 例の製品の機能の重要度と、いまのコスト
EXAMPLE_WEIGHTS = pd.Series({"light": 40, "support": 30, "adjust": 20, "look": 10})
EXAMPLE_COSTS = pd.Series({"light": 450, "support": 400, "adjust": 150, "look": 200})


def example_moves(p3_quantity: int) -> pd.DataFrame:
    """例の経路を、隣り合う工程の間の運搬の表にする。P3 の運搬量を差し替える。"""
    routes = EXAMPLE_ROUTES | {"P3": (EXAMPLE_ROUTES["P3"][0], p3_quantity)}
    rows = [
        (start, end, quantity)
        for route, quantity in routes.values()
        for start, end in zip(route, route[1:], strict=False)
    ]
    return pd.DataFrame(rows, columns=["from", "to", "quantity"])


def plot_di_and_value(p3_quantity: int, target_cost: int) -> Figure:
    """左に DI 分析の散布図、右に機能ごとの価値の棒グラフを描いた図を返す。

    図の中の文字は英語にする。
    """
    table = di_analysis(example_moves(p3_quantity), EXAMPLE_POSITIONS)
    targets = ve_targets(
        function_evaluation(EXAMPLE_WEIGHTS, target_cost), EXAMPLE_COSTS
    ).loc[EXAMPLE_WEIGHTS.index]
    fig, (left, right) = plt.subplots(1, 2, figsize=(10, 4))
    left.scatter(table["distance"], table["intensity"])
    pairs = table.reset_index()
    for start, end, distance, intensity in zip(
        pairs["from"], pairs["to"], pairs["distance"], pairs["intensity"], strict=True
    ):
        left.annotate(
            f"{start[0].upper()}-{end[0].upper()}",
            (distance, intensity),
            xytext=(4, 4),
            textcoords="offset points",
        )
    left.set_xlim(0, 40)
    left.set_ylim(0, 160)
    left.set_xlabel("Distance (D)")
    left.set_ylabel("Intensity (I)")
    left.set_title(f"DI chart: total D x I {table['di'].sum()}")
    colors = ["tab:red" if v < 1 else "tab:blue" for v in targets["value"]]
    right.bar(targets.index, targets["value"], color=colors)
    right.axhline(1, color="gray", linestyle="--")
    right.set_ylim(0, 2.5)
    right.set_ylabel("Value index (F / C)")
    right.set_title(f"Value index: target cost {target_cost}")
    fig.tight_layout()
    plt.close(fig)
    return fig
