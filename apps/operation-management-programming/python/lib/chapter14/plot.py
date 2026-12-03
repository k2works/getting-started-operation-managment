"""時間の目盛りに合わせたアローダイアグラム。作業 C の所要時間を動かす。"""

import matplotlib.pyplot as plt
from matplotlib.figure import Figure

from lib.chapter14.pert import Activity, critical_path, earliest_times, project_duration

# 例の計画。結合点 2 から 3 へのダミーは、A が終わるまで D と F を始めない、という順序
EXAMPLE = {
    "A": Activity(1, 2, 3),
    "B": Activity(1, 3, 5),
    "C": Activity(2, 4, 4),
    "D": Activity(3, 4, 3),
    "E": Activity(4, 5, 2),
    "F": Activity(3, 5, 4),
    "dummy": Activity(2, 3, 0),
}
# 結合点を描く高さ
NODE_ROWS = {1: 1, 2: 2, 3: 0, 4: 2, 5: 1}


def plot_network(c_duration: int) -> Figure:
    """結合点を最早結合点時刻の位置に打ち、作業の矢線を引いた図を返す。

    クリティカルパスの矢線は赤、ダミーは破線にする。図の中の文字は英語にする。
    """
    plan = EXAMPLE | {"C": Activity(2, 4, c_duration)}
    times = earliest_times(plan)
    critical = critical_path(plan)
    fig, ax = plt.subplots()
    nodes = sorted(times)
    ax.scatter(
        [times[n] for n in nodes],
        [NODE_ROWS[n] for n in nodes],
        s=400,
        color="white",
        edgecolors="black",
        zorder=3,
    )
    for node in nodes:
        ax.text(
            times[node], NODE_ROWS[node], str(node), ha="center", va="center", zorder=4
        )
    for name, a in plan.items():
        start = (times[a.start], NODE_ROWS[a.start])
        end = (times[a.end], NODE_ROWS[a.end])
        color = "tab:red" if name in critical else "tab:gray"
        style = "--" if a.duration == 0 else "-"
        ax.annotate(
            "",
            xy=end,
            xytext=start,
            arrowprops={
                "arrowstyle": "->",
                "color": color,
                "linestyle": style,
                "shrinkA": 12,
                "shrinkB": 12,
            },
        )
        if a.duration > 0:
            middle = ((start[0] + end[0]) / 2, (start[1] + end[1]) / 2 + 0.1)
            ax.text(*middle, f"{name} ({a.duration})", ha="center")
    ax.set_xlim(-1, 14)
    ax.set_ylim(-0.5, 2.5)
    ax.set_yticks([])
    ax.set_xlabel("Earliest node time (days)")
    path = "-".join(critical)
    ax.set_title(f"Duration: {project_duration(plan)} days, critical: {path}")
    fig.tight_layout()
    plt.close(fig)
    return fig
