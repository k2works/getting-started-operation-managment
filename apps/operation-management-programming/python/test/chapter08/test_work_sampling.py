import pytest

from lib.chapter08.work_sampling import required_observations, simulate_work_sampling


def test_観測回数は信頼度と比率と誤差から求める() -> None:
    # 1.96² × 0.2 × 0.8 ÷ 0.02² = 1536.6… → 1537
    assert required_observations(0.2, 0.02) == 1537


def test_誤差を半分にすると観測回数はおよそ4倍() -> None:
    assert required_observations(0.2, 0.01) == 6147


def test_比率が0_5のとき観測回数は最も多い() -> None:
    assert required_observations(0.5, 0.02) == 2401
    assert required_observations(0.8, 0.02) == required_observations(0.2, 0.02)


def test_信頼度を変えられる() -> None:
    # 2.5758² × 0.2 × 0.8 ÷ 0.02² = 2653.9… → 2654
    assert required_observations(0.2, 0.02, confidence=0.99) == 2654


@pytest.mark.parametrize(
    ("ratio", "error", "confidence"),
    [
        (0, 0.02, 0.95),
        (1, 0.02, 0.95),
        (0.2, 0, 0.95),
        (0.2, 1, 0.95),
        (0.2, 0.02, 0),
        (0.2, 0.02, 1),
    ],
)
def test_観測回数の値の範囲(ratio: float, error: float, confidence: float) -> None:
    with pytest.raises(ValueError, match="0 より大きく 1 より小さく"):
        required_observations(ratio, error, confidence)


def test_同じ種なら同じ観測の結果になる() -> None:
    first = simulate_work_sampling(0.2, 1537, seed=1)
    assert first == simulate_work_sampling(0.2, 1537, seed=1)


def test_観測の比率は誤差の範囲に入ることが多い() -> None:
    inside = [
        abs(simulate_work_sampling(0.2, 1537, seed=s) - 0.2) <= 0.02 for s in range(100)
    ]
    assert sum(inside) >= 90


def test_観測が少ないと比率は大きくぶれる() -> None:
    ratios = [simulate_work_sampling(0.2, 10, seed=s) for s in range(100)]
    assert max(ratios) - min(ratios) >= 0.4


@pytest.mark.parametrize(("ratio", "observations"), [(-0.1, 10), (1.1, 10), (0.2, 0)])
def test_観測の値の範囲(ratio: float, observations: int) -> None:
    with pytest.raises(ValueError):
        simulate_work_sampling(ratio, observations, seed=1)


def test_比率が0か1なら観測の比率もそのまま() -> None:
    assert simulate_work_sampling(0, 10, seed=1) == 0
    assert simulate_work_sampling(1, 10, seed=1) == 1


def test_観測は1回でもよい() -> None:
    assert simulate_work_sampling(0.2, 1, seed=1) in (0, 1)
