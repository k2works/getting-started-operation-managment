import pytest

from lib.chapter19.logistics import (
    dc_tc_tradeoff,
    load_factor,
    loaded_ratio,
    working_ratio,
)


def test_実車率は荷物を積んで走った距離の割合() -> None:
    assert loaded_ratio(loaded_km=150, total_km=200) == 0.75


def test_実働率は動いた日数の割合() -> None:
    assert working_ratio(working_days=27, available_days=30) == 0.9


def test_積載率は積んだ量の積める量に対する割合() -> None:
    assert load_factor(cargo=3.2, capacity=4) == 0.8


@pytest.mark.parametrize(("part", "whole"), [(1, 0), (-1, 10), (11, 10)])
def test_部分は0以上で全体以下_全体は正(part: float, whole: float) -> None:
    for ratio in (loaded_ratio, working_ratio, load_factor):
        with pytest.raises(ValueError, match="全体"):
            ratio(part, whole)


def test_DCは在庫を持って早く届け_TCは在庫を持たずに時間がかかる() -> None:
    result = dc_tc_tradeoff(
        daily_volume=100,
        holding_days=5,
        holding_cost=2,
        supplier_days=2,
        delivery_days=1,
    )
    # DC の在庫は 100 × 5 = 500 個で、1 日の保管費は 500 × 2 = 1000
    assert result == {"DC": (1000, 1), "TC": (0, 3)}


@pytest.mark.parametrize(
    "args", [(-1, 5, 2, 2, 1), (100, -1, 2, 2, 1), (100, 5, 2, -1, 1)]
)
def test_量と日数と費用は0以上(args: tuple[int, int, int, int, int]) -> None:
    with pytest.raises(ValueError, match="0 以上"):
        dc_tc_tradeoff(*args)


def test_部分は0から全体まで_全体は1未満の正でもよい() -> None:
    assert loaded_ratio(0, 100) == 0
    assert working_ratio(30, 30) == 1
    assert load_factor(0.25, 0.5) == 0.5


def test_全体が0ならエラー() -> None:
    with pytest.raises(ValueError, match="全体"):
        load_factor(0, 0)


def test_量と日数と費用は0や1未満でもよい() -> None:
    assert dc_tc_tradeoff(0, 0, 0.5, 0, 0) == {"DC": (0, 0), "TC": (0, 0)}
