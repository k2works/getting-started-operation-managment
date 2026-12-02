import pytest

from lib.sliders import int_slider


def _slider(value: int) -> object:
    return int_slider(value, minimum=0, maximum=100, step=10, label="製品（kg）")


@pytest.mark.parametrize("value", [0, 50, 100])
def test_範囲の中の値はそのまま初期値になる(value: int) -> None:
    slider = int_slider(value, minimum=0, maximum=100, step=10, label="製品（kg）")
    assert (slider.value, slider.min, slider.max, slider.step) == (value, 0, 100, 10)
    assert slider.description == "製品（kg）"
    assert slider.continuous_update is False


@pytest.mark.parametrize("value", [-10, 110])
def test_範囲の外の値は黙って丸めずにエラーにする(value: int) -> None:
    with pytest.raises(ValueError, match="0 以上 100 以下"):
        _slider(value)


def test_刻みに乗らない値はエラーにする() -> None:
    with pytest.raises(ValueError, match="刻み"):
        _slider(55)


def test_刻みは最小値から数える() -> None:
    assert int_slider(13, minimum=3, maximum=103, step=10, label="x").value == 13
    with pytest.raises(ValueError, match="刻み"):
        int_slider(10, minimum=3, maximum=103, step=10, label="x")
