"""管理図、ヒストグラム、抜取検査の OC 曲線を描く。"""

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.axes import Axes
from matplotlib.figure import Figure
from matplotlib.ticker import MaxNLocator

from lib.chapter10.control_chart import (
    ControlLimits,
    load_inspection,
    out_of_control,
    xbar_r_limits,
)
from lib.chapter10.sampling import consumer_risk, oc_curve, producer_risk

SPEC_LOWER, SPEC_UPPER = 49.5, 50.5
GOOD_RATE, BAD_RATE = 0.01, 0.1


def plot_control_chart() -> Figure:
    """工場の検査の記録の X̄ 管理図（上）と R 管理図（下）を返す。

    管理限界の外に出た点に、×印を付ける。図の中の文字は英語にする。
    """
    data = load_inspection()
    xbar, r = xbar_r_limits(data.tolist())
    fig, (top, bottom) = plt.subplots(2, 1, sharex=True)
    _draw_chart(top, data.mean(axis=1).tolist(), xbar, "Xbar (mm)")
    _draw_chart(bottom, np.ptp(data, axis=1).tolist(), r, "R (mm)")
    bottom.set_xlabel("Subgroup (day)")
    fig.tight_layout()
    plt.close(fig)
    return fig


def _draw_chart(
    ax: Axes, values: list[float], limits: ControlLimits, name: str
) -> None:
    """管理図を 1 枚描く。題名に、外に出た群の番号を書く。"""
    numbers = list(range(1, len(values) + 1))
    ax.plot(numbers, values, marker="o", label=name)
    for label, level, style, color in [
        ("UCL", limits.upper, "--", "red"),
        ("CL", limits.center, "-", "green"),
        ("LCL", limits.lower, "--", "red"),
    ]:
        ax.plot(
            [1, len(values)], [level, level], linestyle=style, color=color, label=label
        )
    outside = out_of_control(values, limits)
    ax.scatter(outside, [values[n - 1] for n in outside], marker="x", s=100)
    ax.xaxis.set_major_locator(MaxNLocator(integer=True))
    ax.set_ylabel(name)
    ax.set_title(f"{name}: out of control {outside or 'none'}")


def plot_histogram() -> Figure:
    """工場の検査の 100 個の測定値のヒストグラムに、規格の上限と下限を重ねる。"""
    values = load_inspection().ravel()
    outside = int(((values < SPEC_LOWER) | (values > SPEC_UPPER)).sum())
    fig, ax = plt.subplots()
    edges = np.round(np.arange(49.45, 50.6, 0.05), 2).tolist()
    ax.hist(values, bins=edges, edgecolor="white", label="Parts")
    ax.axvline(SPEC_LOWER, linestyle="--", color="red", label="Spec limits")
    ax.axvline(SPEC_UPPER, linestyle="--", color="red")
    ax.yaxis.set_major_locator(MaxNLocator(integer=True))
    ax.set_xlim(49.4, 50.6)
    ax.set_xlabel("Length (mm)")
    ax.set_ylabel("Parts")
    ax.set_title(f"{len(values)} parts: {outside} out of spec")
    ax.legend(loc="upper left")
    fig.tight_layout()
    plt.close(fig)
    return fig


def plot_oc_curve(sample_size: int, acceptance_number: int) -> Figure:
    """抜取数と合格判定個数を決めた検査の OC 曲線を返す。

    不良率 1% のロットを良いロット、10% のロットを悪いロットとして、
    生産者危険 α と消費者危険 β を題名に書く。図の中の文字は英語にする。
    """
    rates = np.linspace(0, 0.2, 201)
    curve = oc_curve(sample_size, acceptance_number, rates.tolist())
    alpha = producer_risk(sample_size, acceptance_number, GOOD_RATE)
    beta = consumer_risk(sample_size, acceptance_number, BAD_RATE)
    fig, ax = plt.subplots()
    ax.plot(rates, curve, label="OC curve")
    ax.axvline(GOOD_RATE, linestyle="--", color="green", label="Good lot 1%")
    ax.axvline(BAD_RATE, linestyle=":", color="red", label="Bad lot 10%")
    ax.set_xlim(0, 0.2)
    ax.set_ylim(0, 1.05)
    ax.set_xlabel("Defect rate of lot")
    ax.set_ylabel("Probability of acceptance")
    ax.set_title(
        f"n={sample_size}, c={acceptance_number}: alpha {alpha:.3f}, beta {beta:.3f}"
    )
    ax.legend(loc="upper right")
    fig.tight_layout()
    plt.close(fig)
    return fig
