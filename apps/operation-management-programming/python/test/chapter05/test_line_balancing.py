import pytest

from lib.chapter05.line_balancing import (
    assign_stations,
    balance_loss_rate,
    cycle_time,
    line_efficiency,
    minimum_stations,
)

TIMES = {"A": 30, "B": 25, "C": 20, "D": 30, "E": 25, "F": 20}
PREDECESSORS = {"B": ["A"], "C": ["A"], "D": ["B"], "E": ["C"], "F": ["D", "E"]}


def test_サイクルタイムは稼働時間を生産量で割った時間() -> None:
    assert cycle_time(available=28_800, output=480) == 60


def test_割り切れないサイクルタイムは小数になる() -> None:
    assert cycle_time(available=28_800, output=500) == pytest.approx(57.6)


def test_生産量が1ならサイクルタイムは稼働時間() -> None:
    assert cycle_time(available=60, output=1) == 60


@pytest.mark.parametrize("output", [0, -1])
def test_生産量が0以下ならサイクルタイムは求められない(output: int) -> None:
    with pytest.raises(ValueError, match="生産量は 1 以上"):
        cycle_time(available=28_800, output=output)


def test_編成効率は作業時間の合計を工程の数とサイクルタイムの積で割った値() -> None:
    assert line_efficiency([30, 25, 20, 30, 25, 20], stations=3, cycle=60) == (
        pytest.approx(150 / 180)
    )


def test_バランスロス率は1から編成効率を引いた値() -> None:
    loss = balance_loss_rate([30, 25, 20, 30, 25, 20], stations=3, cycle=60)
    assert loss == pytest.approx(30 / 180)


def test_むだのない編成では編成効率は1() -> None:
    assert line_efficiency([30, 30], stations=1, cycle=60) == 1
    assert balance_loss_rate([30, 30], stations=1, cycle=60) == 0


def test_サイクルタイムは1秒未満でもよい() -> None:
    assert line_efficiency([1], stations=2, cycle=0.5) == 1


@pytest.mark.parametrize(("stations", "cycle"), [(0, 60), (3, 0)])
def test_工程の数とサイクルタイムは0より大きい(stations: int, cycle: float) -> None:
    with pytest.raises(ValueError, match="0 より大きく"):
        line_efficiency([30], stations=stations, cycle=cycle)


def test_最小の工程の数は合計をサイクルタイムで割って切り上げた数() -> None:
    assert minimum_stations([30, 25, 20, 30, 25, 20], cycle=60) == 3
    assert minimum_stations([30, 30], cycle=60) == 1
    assert minimum_stations([30, 31], cycle=60) == 2


def test_作業がなければ工程は0() -> None:
    assert minimum_stations([], cycle=60) == 0


def test_先行作業が済んだ中から長い作業を先に割り付ける() -> None:
    stations = assign_stations(TIMES, PREDECESSORS, cycle=60)
    assert stations == [["A", "B"], ["D", "C"], ["E", "F"]]


def test_サイクルタイムを延ばすと工程が減る() -> None:
    stations = assign_stations(TIMES, PREDECESSORS, cycle=90)
    assert stations == [["A", "B", "D"], ["C", "E", "F"]]


def test_サイクルタイムと同じ長さの作業は1つの工程に入る() -> None:
    assert assign_stations({"A": 60, "B": 1}, {}, cycle=60) == [["A"], ["B"]]


def test_同じ長さなら先に書いた作業を選ぶ() -> None:
    assert assign_stations({"A": 20, "B": 20}, {}, cycle=30) == [["A"], ["B"]]


def test_サイクルタイムより長い作業は割り付けられない() -> None:
    with pytest.raises(ValueError, match="作業 B の時間"):
        assign_stations({"A": 30, "B": 61}, {}, cycle=60)


def test_先行作業が見つからなければ割り付けられない() -> None:
    with pytest.raises(ValueError, match="先行する作業"):
        assign_stations({"A": 30, "B": 20}, {"B": ["X"]}, cycle=60)
