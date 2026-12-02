import pytest

from lib.chapter01.productivity import operating_rate, productivity, yield_rate


def test_生産性は産出量を投入量で割った値() -> None:
    assert productivity(output=200, inputs=4) == 50


def test_割り切れない生産性は小数になる() -> None:
    assert productivity(output=10, inputs=4) == 2.5


def test_産出量が0なら生産性は0() -> None:
    assert productivity(output=0, inputs=4) == 0


def test_投入量は0より大きく産出量は0以上でなければならない() -> None:
    with pytest.raises(ValueError, match="投入量は 0 より大きく"):
        productivity(output=10, inputs=0)
    with pytest.raises(ValueError, match="投入量は 0 より大きく"):
        productivity(output=10, inputs=-1)
    with pytest.raises(ValueError, match="産出量は 0 以上"):
        productivity(output=-1, inputs=4)


def test_投入量が1のときは産出量がそのまま生産性になる() -> None:
    assert productivity(output=7, inputs=1) == 7


def test_歩留りは製品の量を投入した材料の量で割った値() -> None:
    assert yield_rate(output=68, material=80) == 0.85


def test_材料がすべて製品になれば歩留りは1() -> None:
    assert yield_rate(output=80, material=80) == 1


def test_製品の量は投入した材料の量を超えられない() -> None:
    with pytest.raises(ValueError, match="材料の量を超えられない"):
        yield_rate(output=81, material=80)


def test_稼働率は稼働した時間を利用できる時間で割った値() -> None:
    assert operating_rate(operating=420, available=480) == 0.875


def test_止まらなければ稼働率は1() -> None:
    assert operating_rate(operating=480, available=480) == 1


def test_稼働した時間は利用できる時間を超えられない() -> None:
    with pytest.raises(ValueError, match="利用できる時間を超えられない"):
        operating_rate(operating=481, available=480)
