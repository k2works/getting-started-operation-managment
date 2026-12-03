import dataclasses
import math

import numpy as np
import pytest
from scipy import integrate
from scipy.stats import norm

from lib.chapter10.control_chart import (
    CONTROL_CHART_FACTORS,
    ControlLimits,
    load_inspection,
    out_of_control,
    xbar_r_limits,
)

SUBGROUPS = [[10, 12, 11], [9, 11, 13], [11, 11, 14]]


def test_X管理図の中心線は群の平均の平均() -> None:
    xbar, _ = xbar_r_limits(SUBGROUPS)
    # 群の平均は 11、11、12 なので、中心線は 34 / 3
    assert xbar.center == pytest.approx(34 / 3)


def test_R管理図の中心線は範囲の平均() -> None:
    _, r = xbar_r_limits(SUBGROUPS)
    # 範囲は 2、4、3 なので、中心線は 3
    assert r.center == pytest.approx(3)


def test_X管理図の管理限界は中心線から係数A2と範囲の平均の積だけ離す() -> None:
    xbar, _ = xbar_r_limits(SUBGROUPS)
    # 群の大きさ 3 の A2 は 1.023。1.023 × 3 = 3.069
    assert xbar.upper == pytest.approx(34 / 3 + 3.069)
    assert xbar.lower == pytest.approx(34 / 3 - 3.069)


def test_R管理図の管理限界は範囲の平均の係数倍() -> None:
    _, r = xbar_r_limits(SUBGROUPS)
    # 群の大きさ 3 の D3 は 0、D4 は 2.574
    assert r.lower == 0
    assert r.upper == pytest.approx(7.722)


def test_群の大きさが7以上ならR管理図に下方管理限界がある() -> None:
    _, r = xbar_r_limits([[1, 2, 3, 4, 5, 6, 7], [2, 2, 2, 2, 2, 2, 4]])
    # 範囲の平均は 4、D3 は 0.076、D4 は 1.924
    assert r.lower == pytest.approx(0.304)
    assert r.upper == pytest.approx(7.696)


@pytest.mark.parametrize("size", [1, 11])
def test_群の大きさは2以上10以下(size: int) -> None:
    with pytest.raises(ValueError, match="群の大きさは 2 以上 10 以下"):
        xbar_r_limits([[1] * size, [2] * size])


@pytest.mark.parametrize("subgroups", [[], [[1, 2], [3]]])
def test_群を行にした表でなければ計算しない(subgroups: list[list[int]]) -> None:
    with pytest.raises(ValueError, match="群を行にした表"):
        xbar_r_limits(subgroups)


def test_限界線の外に出た点の番号を1から数えて返す() -> None:
    limits = ControlLimits(lower=8, center=10, upper=12)
    assert out_of_control([10, 12.5, 7, 11], limits) == [2, 3]


def test_限界線の上の点は外に出ていないとみなす() -> None:
    limits = ControlLimits(lower=8, center=10, upper=12)
    assert out_of_control([8, 12], limits) == []
    # 0.1 + 0.2 は 0.30000000000000004 になるが、限界線 0.3 の上とみなす
    assert out_of_control([0.1 + 0.2], ControlLimits(0, 0.1, 0.3)) == []


def test_管理図の線は書き換えられない() -> None:
    limits = ControlLimits(lower=8, center=10, upper=12)
    with pytest.raises(dataclasses.FrozenInstanceError):
        limits.upper = 13  # type: ignore[misc]


def test_範囲が0でも下方管理限界0の外には出ない() -> None:
    assert out_of_control([0, 1], ControlLimits(0, 1, 2)) == []


def _d2(size: int) -> float:
    """範囲の平均を標準偏差で割った値（正規分布の数値積分で求める）。"""

    def integrand(x: float) -> float:
        return float(1 - norm.cdf(x) ** size - (1 - norm.cdf(x)) ** size)

    value, _ = integrate.quad(integrand, -np.inf, np.inf)
    return float(value)


@pytest.mark.parametrize("size", range(2, 11))
def test_係数A2は正規分布から求めた値と表の桁まで一致する(size: int) -> None:
    a2, _, _ = CONTROL_CHART_FACTORS[size]
    assert a2 == pytest.approx(3 / (_d2(size) * math.sqrt(size)), abs=5e-4)


@pytest.mark.parametrize("size", range(2, 11))
def test_係数D3とD4は乱数で作った範囲のばらつきと合う(size: int) -> None:
    ranges = np.ptp(np.random.default_rng(1).normal(size=(200_000, size)), axis=1)
    spread = 3 * ranges.std() / ranges.mean()
    _, d3, d4 = CONTROL_CHART_FACTORS[size]
    assert d4 == pytest.approx(1 + spread, abs=0.01)
    assert d3 == pytest.approx(max(1 - spread, 0), abs=0.01)


def test_工場の検査の記録は5個ずつ20群() -> None:
    data = load_inspection()
    assert data.shape == (20, 5)
    assert data[0].tolist() == [49.85, 50.05, 50.12, 49.94, 49.84]


def test_工場の検査では第17群だけが管理限界の外に出る() -> None:
    data = load_inspection()
    xbar, r = xbar_r_limits(data.tolist())
    assert out_of_control(data.mean(axis=1).tolist(), xbar) == [17]
    assert out_of_control(np.ptp(data, axis=1).tolist(), r) == []
