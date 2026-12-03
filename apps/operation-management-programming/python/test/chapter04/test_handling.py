import pytest

from lib.chapter04.handling import average_activity_index


def test_平均活性示数は停滞の活性示数の平均() -> None:
    assert average_activity_index([0, 2, 2, 4]) == 2


def test_割り切れない平均は小数になる() -> None:
    assert average_activity_index([0, 1, 1]) == pytest.approx(2 / 3)


def test_活性示数は0から4() -> None:
    assert average_activity_index([0]) == 0
    assert average_activity_index([4]) == 4


@pytest.mark.parametrize("indices", [[-1, 2], [2, 5]])
def test_範囲の外の活性示数は受け付けない(indices: list[int]) -> None:
    with pytest.raises(ValueError, match="0 から 4"):
        average_activity_index(indices)


def test_停滞がなければ平均は求められない() -> None:
    with pytest.raises(ValueError, match="停滞が 1 つもない"):
        average_activity_index([])
