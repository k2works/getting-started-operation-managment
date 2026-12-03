from collections.abc import Callable

import pytest

from lib.chapter15.scheduling import (
    Bar,
    backward_schedule,
    forward_schedule,
    gantt_bars,
    johnson_order,
    makespan,
    spare_capacity,
)

JOBS = {"A": (3, 6), "B": (7, 2), "C": (4, 4), "D": (5, 8), "E": (2, 3)}


def test_ジョンソン法は前の機械が短い仕事を前に_後の機械が短い仕事を後ろに置く() -> (
    None
):
    # 前: E(2)・A(3)・C(4)・D(5) を前の機械の短い順。後ろ: B だけ
    assert johnson_order(JOBS) == ["E", "A", "C", "D", "B"]


def test_後ろに置く仕事は後の機械の長い順() -> None:
    jobs = {"P": (5, 1), "Q": (6, 3), "R": (2, 4)}
    assert johnson_order(jobs) == ["R", "Q", "P"]


def test_2つの機械の時間が同じ仕事は前に置く() -> None:
    assert johnson_order({"P": (4, 4), "Q": (5, 1)}) == ["P", "Q"]


def test_同じ時間の仕事は元の並びのまま() -> None:
    assert johnson_order({"P": (2, 5), "Q": (2, 6)}) == ["P", "Q"]


def test_総所要時間は後の機械が最後の仕事を終える時刻() -> None:
    assert makespan(["A", "B", "C", "D", "E"], JOBS) == 30
    assert makespan(johnson_order(JOBS), JOBS) == 25


def test_ガントチャートの棒は機械ごとの始まりと終わり() -> None:
    bars = gantt_bars(["E", "A"], JOBS)
    assert bars == [
        Bar("E", 1, 0, 2),
        Bar("A", 1, 2, 5),
        Bar("E", 2, 2, 5),
        Bar("A", 2, 5, 11),
    ]


def test_後の機械は前の機械が終わるまで待つ() -> None:
    # 後の機械は E を 5 に終えるが、B が前の機械を出る 9 まで待つ
    bars = gantt_bars(["E", "B"], JOBS)
    assert Bar("B", 2, 9, 11) in bars


@pytest.mark.parametrize("jobs", [{}, {"A": (3, -1)}])
def test_仕事は1つ以上で時間は0以上(jobs: dict[str, tuple[int, int]]) -> None:
    with pytest.raises(ValueError, match="仕事"):
        johnson_order(jobs)


def test_並びにない仕事は計算しない() -> None:
    with pytest.raises(ValueError, match="仕事"):
        makespan(["A", "Z"], JOBS)


def test_フォワードは開始日から工程を順に積む() -> None:
    assert forward_schedule([3, 2, 4], start=10) == [(10, 13), (13, 15), (15, 19)]


def test_バックワードは納期から工程を逆に積む() -> None:
    assert backward_schedule([3, 2, 4], due=20) == [(11, 14), (14, 16), (16, 20)]


def test_バックワードの始まりが過去なら間に合わない() -> None:
    assert backward_schedule([3, 2, 4], due=5)[0] == (-4, -1)


@pytest.mark.parametrize("schedule", [forward_schedule, backward_schedule])
def test_工程の時間は0以上(
    schedule: Callable[[list[int], int], list[tuple[int, int]]],
) -> None:
    with pytest.raises(ValueError, match="工程"):
        schedule([3, -1], 0)


def test_余力は能力から負荷を引く_負なら能力が足りない() -> None:
    loads = {"cut": 30, "weld": 45, "paint": 40}
    assert spare_capacity(loads, capacity=40) == {"cut": 10, "weld": -5, "paint": 0}


def test_能力は正でなければならない() -> None:
    with pytest.raises(ValueError, match="能力"):
        spare_capacity({"cut": 30}, capacity=0)


def test_時間0の仕事と工程も扱える_同じ棒は集合で1つ() -> None:
    assert johnson_order({"P": (0, 3), "Q": (2, 0)}) == ["P", "Q"]
    assert forward_schedule([0, 2], start=5) == [(5, 5), (5, 7)]
    assert len({Bar("A", 1, 0, 3), Bar("A", 1, 0, 3)}) == 1


def test_仕事のない並びの総所要時間は0_能力1も計算する() -> None:
    assert makespan([], {"A": (3, 6)}) == 0
    assert spare_capacity({"cut": 1}, capacity=1) == {"cut": 0}
