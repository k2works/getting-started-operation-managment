import pytest

from lib.chapter04.standard_time import (
    normal_time,
    standard_time,
    standard_time_external,
    standard_time_internal,
)


def test_正味時間は観測時間にレイティング係数を掛けた時間() -> None:
    assert normal_time(observed=50, rating_percent=120) == 60


def test_レイティングを省くと観測時間がそのまま正味時間になる() -> None:
    assert normal_time(observed=50) == 50


def test_遅い作業者のレイティングは100より小さい() -> None:
    assert normal_time(observed=80, rating_percent=75) == 60


def test_割り切れない正味時間は小数になる() -> None:
    assert normal_time(observed=45, rating_percent=110) == pytest.approx(49.5)


def test_レイティング係数は1でもよい() -> None:
    assert normal_time(observed=100, rating_percent=1) == 1


def test_観測時間は0以上でなければならない() -> None:
    assert normal_time(observed=0, rating_percent=120) == 0
    with pytest.raises(ValueError, match="観測時間は 0 以上"):
        normal_time(observed=-1)


@pytest.mark.parametrize("rating", [0, -1])
def test_レイティング係数は0より大きくなければならない(rating: int) -> None:
    with pytest.raises(ValueError, match="レイティング係数は 0 より大きく"):
        normal_time(observed=50, rating_percent=rating)


def test_外掛け法は正味時間に余裕率の分を足す() -> None:
    assert standard_time_external(normal=60, allowance_rate=0.2) == pytest.approx(72)


def test_内掛け法は正味時間を1から余裕率を引いた値で割る() -> None:
    assert standard_time_internal(normal=60, allowance_rate=0.2) == pytest.approx(75)


def test_同じ余裕率なら内掛け法のほうが長い() -> None:
    external = standard_time_external(normal=60, allowance_rate=0.1)
    internal = standard_time_internal(normal=60, allowance_rate=0.1)
    assert external < internal


def test_余裕率が0ならどちらも正味時間() -> None:
    assert standard_time_external(normal=60, allowance_rate=0) == 60
    assert standard_time_internal(normal=60, allowance_rate=0) == 60


def test_余裕率はマイナスにできない() -> None:
    with pytest.raises(ValueError, match="余裕率は 0 以上"):
        standard_time_external(normal=60, allowance_rate=-0.1)
    with pytest.raises(ValueError, match="余裕率は 0 以上 1 未満"):
        standard_time_internal(normal=60, allowance_rate=-0.1)


def test_内掛け法の余裕率は1未満() -> None:
    with pytest.raises(ValueError, match="余裕率は 0 以上 1 未満"):
        standard_time_internal(normal=60, allowance_rate=1)


def test_外掛け法の余裕率は1以上でもよい() -> None:
    assert standard_time_external(normal=60, allowance_rate=1) == 120


def test_観測時間から標準時間を求める() -> None:
    time = standard_time(50, rating_percent=120, allowance_rate=0.2)
    assert time == pytest.approx(72)


def test_方式を指定すると内掛け法で求める() -> None:
    time = standard_time(50, rating_percent=120, allowance_rate=0.2, method="internal")
    assert time == pytest.approx(75)


def test_レイティングと余裕を省くと観測時間になる() -> None:
    assert standard_time(50) == 50


def test_知らない方式は受け付けない() -> None:
    with pytest.raises(ValueError, match="external か internal"):
        standard_time(50, method="outer")
