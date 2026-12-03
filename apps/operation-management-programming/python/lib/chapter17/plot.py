"""負荷時間が、停止・性能・不良のロスで削られていく様子の横棒グラフ。"""

import matplotlib.pyplot as plt
from matplotlib.figure import Figure

from lib.chapter17.effectiveness import overall_equipment_effectiveness, time_breakdown

# 例の 1 日。負荷時間（分）、基準サイクルタイム（分）、加工数
LOADING_TIME = 480
CYCLE_TIME = 0.5
PROCESSED = 720
STEPS = [
    ("operating", "Downtime loss"),
    ("net", "Performance loss"),
    ("value", "Defect loss"),
]


def plot_time_losses(downtime: int, good: int) -> Figure:
    """停止時間と良品の数から、時間の削られ方を上から下へ描いた図を返す。

    図の中の文字は英語にする。
    """
    day = (LOADING_TIME, downtime, CYCLE_TIME, PROCESSED, good)
    times = time_breakdown(*day)
    oee = overall_equipment_effectiveness(*day)
    fig, ax = plt.subplots(figsize=(8, 3.5))
    ax.barh(3, times["loading"], color="tab:gray")
    before = times["loading"]
    for row, (key, loss) in zip([2, 1, 0], STEPS, strict=True):
        ax.barh(row, times[key], color="tab:blue")
        ax.barh(row, before - times[key], left=times[key], color="tab:orange")
        ax.text(before + 5, row, f"{loss} {before - times[key]:g}", va="center")
        before = times[key]
    ax.set_yticks([3, 2, 1, 0], ["Loading", "Operating", "Net", "Value"])
    ax.set_xlim(0, 700)
    ax.set_xlabel("Minutes")
    ax.set_title(f"OEE {oee:.1%} (value time {times['value']:g} / {LOADING_TIME})")
    fig.tight_layout()
    plt.close(fig)
    return fig
