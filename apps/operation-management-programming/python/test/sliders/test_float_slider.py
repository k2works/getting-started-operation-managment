import pytest

from lib.sliders import float_slider


@pytest.mark.parametrize("value", [-1.0, 0.0, 0.3, 1.0])
def test_範囲の中で刻みに乗る値はそのまま初期値になる(value: float) -> None:
    slider = float_slider(value, minimum=-1.0, maximum=1.0, step=0.1, label="比率")
    assert slider.value == pytest.approx(value)
    assert (slider.min, slider.max, slider.step) == (-1.0, 1.0, 0.1)
    assert slider.description == "比率"
    assert slider.continuous_update is False


@pytest.mark.parametrize("value", [-1.1, 1.1])
def test_範囲の外の値は黙って丸めずにエラーにする(value: float) -> None:
    with pytest.raises(ValueError, match="以上"):
        float_slider(value, minimum=-1.0, maximum=1.0, step=0.1, label="比率")


def test_刻みに乗らない値はエラーにする() -> None:
    with pytest.raises(ValueError, match="刻み"):
        float_slider(0.25, minimum=-1.0, maximum=1.0, step=0.1, label="比率")


def test_刻みは最小値から数える() -> None:
    # 最小値の 2 倍が刻みの整数倍にならない値を選ぶ（足し算との取り違えを見つける）
    slider = float_slider(0.33, minimum=0.03, maximum=0.93, step=0.1, label="x")
    assert slider.value == pytest.approx(0.33)
    with pytest.raises(ValueError, match="刻み"):
        float_slider(0.3, minimum=0.03, maximum=0.93, step=0.1, label="x")
