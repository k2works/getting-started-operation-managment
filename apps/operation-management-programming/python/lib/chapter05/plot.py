"""ピッチダイアグラム。工程ごとの作業時間の棒と、サイクルタイムの水平線を描く。"""

import matplotlib.pyplot as plt
from matplotlib.figure import Figure

from lib.chapter05.line_balancing import assign_stations, line_efficiency

LINE_TIMES = {"A": 30, "B": 25, "C": 20, "D": 30, "E": 25, "F": 20}
LINE_PREDECESSORS = {"B": ["A"], "C": ["A"], "D": ["B"], "E": ["C"], "F": ["D", "E"]}


def plot_line_balance(cycle: int) -> Figure:
    """例の 6 つの作業を、サイクルタイムで工程に割り付けた図を返す。

    図の中の文字は英語にする。
    """
    stations = assign_stations(LINE_TIMES, LINE_PREDECESSORS, cycle)
    loads = []
    for station in stations:
        load = 0
        for name in station:
            load += LINE_TIMES[name]
        loads.append(load)
    efficiency = line_efficiency(list(LINE_TIMES.values()), len(stations), cycle)
    positions = list(range(len(stations)))
    fig, ax = plt.subplots()
    ax.bar(positions, loads, color="tab:blue")
    ax.plot([-0.5, len(stations) - 0.5], [cycle, cycle], color="tab:red")
    ax.set_xticks(positions, [f"S{n + 1}" for n in positions])
    ax.set_ylim(0, cycle * 1.25)
    ax.set_ylabel("seconds")
    ax.set_title(
        f"Cycle {cycle} s: {len(stations)} stations, efficiency {efficiency:.1%}"
    )
    fig.tight_layout()
    plt.close(fig)
    return fig
