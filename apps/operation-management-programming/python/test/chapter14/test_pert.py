from dataclasses import replace

import pytest

from lib.chapter14.pert import (
    Activity,
    critical_path,
    earliest_times,
    latest_times,
    project_duration,
    total_floats,
)

PROJECT = {
    "A": Activity(1, 2, 3),
    "B": Activity(1, 3, 5),
    "C": Activity(2, 4, 4),
    "D": Activity(3, 4, 3),
    "E": Activity(4, 5, 2),
    "F": Activity(3, 5, 4),
    "dummy": Activity(2, 3, 0),
}


def test_作業は始まりと終わりの結合点と所要時間() -> None:
    activity = Activity(1, 2, 3)
    assert (activity.start, activity.end, activity.duration) == (1, 2, 3)


@pytest.mark.parametrize(
    ("start", "end", "duration", "message"),
    [(1, 2, -1, "所要時間"), (2, 2, 3, "結合点")],
)
def test_おかしな作業は作れない(
    start: int, end: int, duration: int, message: str
) -> None:
    with pytest.raises(ValueError, match=message):
        Activity(start, end, duration)


def test_最早結合点時刻は前の作業の終わりの最大() -> None:
    # 結合点 3 は、B の 5 日と、A からダミーを通る 3 日の遅いほう
    assert earliest_times(PROJECT) == {1: 0, 2: 3, 3: 5, 4: 8, 5: 10}


def test_ダミーは時間を持たずに順序だけを伝える() -> None:
    longer_a = PROJECT | {"A": replace(PROJECT["A"], duration=6)}
    assert earliest_times(longer_a)[3] == 6


def test_最遅結合点時刻は後の作業の始まりの最小() -> None:
    assert latest_times(PROJECT) == {1: 0, 2: 4, 3: 5, 4: 8, 5: 10}


def test_余裕は最遅の終わりから最早の始まりと所要時間を引く() -> None:
    assert total_floats(PROJECT) == {
        "A": 1,
        "B": 0,
        "C": 1,
        "D": 0,
        "E": 0,
        "F": 1,
        "dummy": 2,
    }


def test_クリティカルパスは余裕0の作業を始まりの順に並べる() -> None:
    assert critical_path(PROJECT) == ["B", "D", "E"]
    assert project_duration(PROJECT) == 10


def test_クリティカルパスが2本になることがある() -> None:
    longer_c = PROJECT | {"C": replace(PROJECT["C"], duration=5)}
    assert critical_path(longer_c) == ["A", "B", "C", "D", "E"]


def test_作業の順序が輪になっていたら計算しない() -> None:
    loop = PROJECT | {"back": Activity(4, 2, 1)}
    with pytest.raises(ValueError, match="cycle"):
        earliest_times(loop)


def test_同じ作業は集合で1つにまとまる() -> None:
    assert len({Activity(1, 2, 3), Activity(1, 2, 3)}) == 1


def test_余裕のないダミーはクリティカルパスに入れない_1日の作業は入れる() -> None:
    plan = {
        "A": Activity(1, 2, 3),
        "dummy": Activity(2, 3, 0),
        "B": Activity(1, 3, 2),
        "C": Activity(3, 4, 1),
    }
    assert critical_path(plan) == ["A", "C"]
