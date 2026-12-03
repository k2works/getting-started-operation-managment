import pytest

from lib.chapter10.sampling import (
    acceptance_probability,
    consumer_risk,
    oc_curve,
    producer_risk,
)


def test_不良がなければロットは必ず合格する() -> None:
    assert acceptance_probability(50, 1, 0) == 1


def test_合格判定個数0なら1個も不良を引かない確率() -> None:
    # 不良率 10% のロットから 10 個抜き取り、全部が良品である確率は 0.9 の 10 乗
    assert acceptance_probability(10, 0, 0.1) == pytest.approx(0.9**10)


def test_合格判定個数1なら不良が0個か1個の確率() -> None:
    # 0.9⁵ + 5 × 0.1 × 0.9⁴ = 0.59049 + 0.32805
    assert acceptance_probability(5, 1, 0.1) == pytest.approx(0.91854)


def test_全部が不良なら合格判定個数が抜取数より少ない限り不合格() -> None:
    assert acceptance_probability(5, 4, 1) == 0
    assert acceptance_probability(5, 5, 1) == 1


def test_OC曲線は不良率が上がるほど合格の確率が下がる() -> None:
    curve = oc_curve(50, 1, [0, 0.01, 0.05, 0.1])
    assert curve.tolist() == pytest.approx([1, 0.9106, 0.2794, 0.0338], abs=1e-4)


def test_生産者危険は良いロットが不合格になる確率() -> None:
    # 不良率 1% のロットを、抜取数 50、合格判定個数 1 で検査する
    assert producer_risk(50, 1, 0.01) == pytest.approx(0.0894, abs=1e-4)


def test_消費者危険は悪いロットが合格になる確率() -> None:
    # 不良率 10% のロットを、抜取数 50、合格判定個数 1 で検査する
    assert consumer_risk(50, 1, 0.1) == pytest.approx(0.0338, abs=1e-4)


def test_抜取数を増やすと2つの危険がともに下がる() -> None:
    assert producer_risk(100, 3, 0.01) < producer_risk(50, 1, 0.01)
    assert consumer_risk(100, 3, 0.1) < consumer_risk(50, 1, 0.1)


def test_抜取数1でも検査できる() -> None:
    assert acceptance_probability(1, 0, 0.1) == pytest.approx(0.9)


@pytest.mark.parametrize(("size", "number"), [(0, 0), (5, 6), (5, -1)])
def test_合格判定個数は0以上抜取数以下(size: int, number: int) -> None:
    with pytest.raises(ValueError, match="抜取数は 1 以上"):
        acceptance_probability(size, number, 0.1)


@pytest.mark.parametrize("rate", [-0.1, 1.1])
def test_不良率は0以上1以下(rate: float) -> None:
    with pytest.raises(ValueError, match="不良率は 0 以上 1 以下"):
        acceptance_probability(50, 1, rate)
