"""歩留りの図。左の列に投入した材料、右の列に製品とロスを積む。"""

import matplotlib.pyplot as plt
from matplotlib.figure import Figure

from lib.chapter01.productivity import yield_rate

_LEFT, _RIGHT = 0, 1


def plot_yield(output: int, loss: int) -> Figure:
    """製品の量とロスの量から、左右の高さがそろう積み上げ棒の図を返す。

    投入した材料の量は、製品とロスの合計にする（材料 = 製品 + ロス）。
    図の中の文字は、日本語フォントがない環境でも表示できるように、英語にする。
    """
    material = output + loss
    rate = yield_rate(output, material)
    fig, ax = plt.subplots()
    ax.bar(_LEFT, material, label="Material", color="tab:blue")
    ax.bar(_RIGHT, output, label="Output", color="tab:green")
    ax.bar(
        _RIGHT,
        loss,
        bottom=output,
        label="Loss",
        color="white",
        edgecolor="tab:red",
        hatch="//",
    )
    ax.set_xticks([_LEFT, _RIGHT], ["Input", "Output + loss"])
    ax.set_ylim(0, material * 1.25)
    ax.set_ylabel("kg")
    ax.set_title(f"Yield {rate:.1%}")
    ax.legend(loc="upper center", ncols=3, fontsize="small")
    fig.tight_layout()
    plt.close(fig)
    return fig
