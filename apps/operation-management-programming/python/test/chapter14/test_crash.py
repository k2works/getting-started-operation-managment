import pytest

from lib.chapter14.crash import Crash, crash_schedule
from lib.chapter14.pert import Activity, project_duration

PROJECT = {
    "A": Activity(1, 2, 3),
    "B": Activity(1, 3, 5),
    "C": Activity(2, 4, 4),
    "D": Activity(3, 4, 3),
    "E": Activity(4, 5, 2),
    "F": Activity(3, 5, 4),
    "dummy": Activity(2, 3, 0),
}
CRASHES = {
    "A": Crash(2, 30),
    "B": Crash(3, 50),
    "C": Crash(3, 25),
    "D": Crash(2, 40),
    "E": Crash(1, 60),
    "F": Crash(3, 10),
}


def test_1日短くするにはクリティカルパスの費用の安い作業を縮める() -> None:
    shortened, cost = crash_schedule(PROJECT, CRASHES, target=9)
    assert project_duration(shortened) == 9
    assert shortened["D"].duration == 2
    assert cost == 40


def test_クリティカルパスが何本もあれば全部を縮める組の安いほうを選ぶ() -> None:
    # 9 日の時点で、B-D-E、A-C-E、B-F の 3 本がクリティカルパス
    shortened, cost = crash_schedule(PROJECT, CRASHES, target=8)
    assert project_duration(shortened) == 8
    durations = {name: shortened[name].duration for name in ["D", "E", "F"]}
    assert durations == {"D": 2, "E": 1, "F": 3}
    assert cost == 40 + 60 + 10


def test_目標がすでに満たされていれば縮めない() -> None:
    shortened, cost = crash_schedule(PROJECT, CRASHES, target=10)
    assert shortened == PROJECT
    assert cost == 0


def test_縮められる限界を超える目標は計算しない() -> None:
    with pytest.raises(ValueError, match="短くできない"):
        crash_schedule(PROJECT, CRASHES, target=5)


def test_最短の所要時間と費用は0以上() -> None:
    with pytest.raises(ValueError, match="最短"):
        Crash(-1, 10)
    with pytest.raises(ValueError, match="費用"):
        Crash(1, -10)


def test_最短の所要時間と費用は0でもよい_同じ短縮は集合で1つ() -> None:
    assert len({Crash(0, 0), Crash(0, 0)}) == 1


def test_並んだ2つの経路は一緒に縮める() -> None:
    plan = {"A": Activity(1, 2, 3), "B": Activity(1, 2, 3)}
    crashes = {"A": Crash(1, 10), "B": Crash(1, 20)}
    shortened, cost = crash_schedule(plan, crashes, target=2)
    assert (shortened["A"].duration, shortened["B"].duration, cost) == (2, 2, 30)


def test_費用が同じなら先に始まる作業を縮める() -> None:
    plan = {"A": Activity(1, 2, 3), "B": Activity(2, 3, 3)}
    crashes = {"A": Crash(1, 10), "B": Crash(1, 10)}
    shortened, _ = crash_schedule(plan, crashes, target=5)
    assert (shortened["A"].duration, shortened["B"].duration) == (2, 3)
