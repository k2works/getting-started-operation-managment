"""スライダーの仕様から作るセルのコードのテスト。"""

import matplotlib.pyplot as plt
from matplotlib.figure import Figure

from tools.sliders import FloatRange, Interaction, IntRange


def plot_sample(rate: float, amount: int) -> Figure:
    """テスト用の描画の関数（スライダーのコードを作るだけで、呼ばない）。"""
    fig, _ = plt.subplots()
    plt.close(fig)
    return fig


def test_範囲の型に合わせてスライダーの作り方を選ぶ() -> None:
    source = Interaction(
        plot_sample,
        {
            "rate": FloatRange(-1.0, 1.0, 0.1, "比率"),
            "amount": IntRange(0, 100, 10, "量"),
        },
    ).source()
    assert "from lib.sliders import float_slider, int_slider\n" in source
    assert "    rate=float_slider(\n" in source
    assert "        minimum=-1.0,\n" in source
    assert "        step=0.1,\n" in source
    assert "    amount=int_slider(\n" in source


def test_使う作り方だけを読み込む() -> None:
    only_float = Interaction(
        plot_sample, {"rate": FloatRange(-1.0, 1.0, 0.1, "比率")}
    ).source()
    assert "from lib.sliders import float_slider\n" in only_float
