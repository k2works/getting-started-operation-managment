"""ノートブックで使うスライダー（ipywidgets）を作る。"""

import math

from ipywidgets import FloatSlider, IntSlider


def int_slider(
    value: int, *, minimum: int, maximum: int, step: int, label: str
) -> IntSlider:
    """整数（個数・金額など）のスライダーを返す。

    IntSlider は、範囲の外の初期値を黙って範囲に丸める。「Parameters」のセルに
    書いた値と違う値で動かないように、先に確かめてエラーにする。
    スライダーは、動かし終えたときに 1 回だけ再計算する。
    """
    if not minimum <= value <= maximum:
        raise ValueError(f"{label}は {minimum} 以上 {maximum} 以下にする: {value}")
    if (value - minimum) % step != 0:
        raise ValueError(f"{label}は {minimum} から {step} 刻みの値にする: {value}")
    return IntSlider(
        value=value,
        min=minimum,
        max=maximum,
        step=step,
        description=label,
        continuous_update=False,
        style={"description_width": "initial"},
    )


def float_slider(
    value: float, *, minimum: float, maximum: float, step: float, label: str
) -> FloatSlider:
    """小数（比率など）のスライダーを返す。確かめる内容は int_slider と同じ。

    小数は誤差があるので、刻みに乗るかは「刻みの数がほぼ整数か」で判定する。
    """
    if not minimum <= value <= maximum:
        raise ValueError(f"{label}は {minimum} 以上 {maximum} 以下にする: {value}")
    steps = (value - minimum) / step
    if not math.isclose(steps, round(steps), abs_tol=1e-9):
        raise ValueError(f"{label}は {minimum} から {step} 刻みの値にする: {value}")
    return FloatSlider(
        value=value,
        min=minimum,
        max=maximum,
        step=step,
        description=label,
        continuous_update=False,
        style={"description_width": "initial"},
    )
