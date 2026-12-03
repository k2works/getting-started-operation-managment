import pytest

from lib.chapter17.reliability import (
    availability,
    failure_frequency,
    failure_intensity,
    mtbf,
    mttr,
)


def test_MTBFは動いた時間の合計を故障の回数で割る() -> None:
    assert mtbf(operating_time=900, failures=3) == 300


def test_MTTRは修理の時間の合計を修理の回数で割る() -> None:
    assert mttr(repair_time=60, repairs=3) == 20


def test_可用率はMTBFをMTBFとMTTRの和で割る() -> None:
    assert availability(300, 20) == pytest.approx(300 / 320)
    assert availability(300, 0) == 1


def test_故障強度率は故障で止まった時間の負荷時間に対する割合() -> None:
    assert failure_intensity(downtime=12, loading_time=480) == 0.025


def test_故障度数率は故障で止まった回数の負荷時間に対する割合() -> None:
    assert failure_frequency(failures=3, loading_time=480) == 0.00625


@pytest.mark.parametrize(("time", "count"), [(900, 0), (-1, 3)])
def test_時間は0以上_回数は正でなければならない(time: float, count: int) -> None:
    with pytest.raises(ValueError, match="回数"):
        mtbf(time, count)
    with pytest.raises(ValueError, match="回数"):
        mttr(time, count)


@pytest.mark.parametrize(("up", "repair"), [(0, 20), (300, -1)])
def test_可用率のMTBFは正_MTTRは0以上(up: float, repair: float) -> None:
    with pytest.raises(ValueError, match="MTBF"):
        availability(up, repair)


@pytest.mark.parametrize(("amount", "loading"), [(12, 0), (-1, 480)])
def test_負荷時間は正_故障の時間と回数は0以上(amount: float, loading: float) -> None:
    with pytest.raises(ValueError, match="負荷時間"):
        failure_intensity(amount, loading)
    with pytest.raises(ValueError, match="負荷時間"):
        failure_frequency(int(amount), loading)


def test_境界の値と小数の結果() -> None:
    assert mtbf(0, 3) == 0
    assert mtbf(900, 1) == 900
    assert mttr(10, 4) == 2.5
    assert availability(0.5, 0.5) == 0.5
    assert failure_intensity(0, 0.5) == 0
