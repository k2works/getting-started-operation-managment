import pytest

from lib.chapter17.effectiveness import (
    overall_equipment_effectiveness,
    performance_rate,
    quality_rate,
    time_availability,
    time_breakdown,
)

# 1 日の例: 負荷時間 480 分、停止 60 分、基準サイクルタイム 0.5 分、加工 720 個、良品 684 個（引数の順）
DAY = (480, 60, 0.5, 720, 684)


def test_時間稼働率は負荷時間のうち止まらずに動いた割合() -> None:
    assert time_availability(480, 60) == 0.875
    assert time_availability(480, 0) == 1


def test_性能稼働率は基準の速さで作った時間を稼働時間で割る() -> None:
    assert performance_rate(0.5, 720, 420) == pytest.approx(360 / 420)
    assert performance_rate(0.5, 840, 420) == 1


def test_良品率は良品の数を加工した数で割る() -> None:
    assert quality_rate(684, 720) == 0.95
    assert quality_rate(720, 720) == 1


def test_設備総合効率は3つの率の掛け算() -> None:
    assert overall_equipment_effectiveness(*DAY) == pytest.approx(0.7125)


def test_設備総合効率は価値を生んだ時間を負荷時間で割ったものと同じ() -> None:
    times = time_breakdown(*DAY)
    oee = overall_equipment_effectiveness(*DAY)
    assert oee == pytest.approx(times["value"] / times["loading"])


def test_時間は停止_性能_不良のロスで削られる() -> None:
    assert time_breakdown(*DAY) == {
        "loading": 480,
        "operating": 420,
        "net": 360,
        "value": 342,
    }


@pytest.mark.parametrize(("loading", "downtime"), [(0, 0), (480, -1), (480, 481)])
def test_負荷時間は正_停止時間は0以上で負荷時間以下(
    loading: float, downtime: float
) -> None:
    with pytest.raises(ValueError, match="時間"):
        time_availability(loading, downtime)


@pytest.mark.parametrize(
    ("cycle", "processed", "operating"),
    [(0.5, 720, 0), (-0.5, 720, 420), (0.5, 900, 420)],
)
def test_基準の速さで作った時間は稼働時間を超えない(
    cycle: float, processed: int, operating: float
) -> None:
    with pytest.raises(ValueError, match="稼働時間"):
        performance_rate(cycle, processed, operating)


@pytest.mark.parametrize(("good", "processed"), [(1, 0), (-1, 720), (721, 720)])
def test_良品は0個以上で加工した数以下(good: int, processed: int) -> None:
    with pytest.raises(ValueError, match="良品"):
        quality_rate(good, processed)


def test_境界の値() -> None:
    assert time_availability(0.5, 0) == 1
    assert time_availability(480, 480) == 0
    assert performance_rate(0.5, 0, 420) == 0
    assert quality_rate(0, 720) == 0
    assert quality_rate(1, 1) == 1
    with pytest.raises(ValueError, match="稼働時間"):
        performance_rate(0, 720, 420)
    with pytest.raises(ValueError, match="良品"):
        quality_rate(0, 0)
