import numpy as np
import pytest

from lib.chapter09.forecast import (
    cumulative_flow,
    exponential_smoothing,
    linear_trend,
    load_demand,
    mean_absolute_deviation,
    moving_average,
    weighted_moving_average,
)

DEMAND = [100, 120, 110, 130]


def test_移動平均は直近の期の平均を次の期の予測にする() -> None:
    # 3 期目の予測は (100 + 120) / 2、…、5 期目の予測は (110 + 130) / 2
    assert moving_average(DEMAND, 2).tolist() == [110, 115, 120]


def test_期間が実績の数と同じなら予測は1つ() -> None:
    assert moving_average(DEMAND, 4).tolist() == [115]


def test_割り切れない移動平均は小数になる() -> None:
    assert moving_average(DEMAND, 3).tolist() == pytest.approx([110, 120])
    assert moving_average([1, 2], 2).tolist() == [1.5]


def test_期間1の移動平均は前の期の実績() -> None:
    assert moving_average(DEMAND, 1).tolist() == DEMAND


@pytest.mark.parametrize("window", [0, 5])
def test_移動平均の期間は1以上で実績の数以下(window: int) -> None:
    with pytest.raises(ValueError, match="期間は 1 以上"):
        moving_average(DEMAND, window)


def test_加重移動平均は新しい期ほど重く見る() -> None:
    # 重みは古い順。4 期目の予測は 0.2 × 100 + 0.3 × 120 + 0.5 × 110 = 111
    forecasts = weighted_moving_average(DEMAND, [0.2, 0.3, 0.5])
    assert forecasts.tolist() == pytest.approx([111, 122])


def test_重みが等しければ加重移動平均は移動平均と同じ() -> None:
    same = weighted_moving_average(DEMAND, [0.5, 0.5])
    assert same.tolist() == pytest.approx(moving_average(DEMAND, 2).tolist())


def test_重み0の期は予測に効かない() -> None:
    forecasts = weighted_moving_average(DEMAND, [0, 1])
    assert forecasts.tolist() == [120, 110, 130]


@pytest.mark.parametrize("weights", [[0.5, 0.4], [0.6, 0.6], [1.2, -0.2]])
def test_重みは0以上で合計が1(weights: list[float]) -> None:
    with pytest.raises(ValueError, match="重み"):
        weighted_moving_average(DEMAND, weights)


def test_指数平滑法は前の予測に誤差のα倍を足す() -> None:
    # 100 + 0.2 × (100 − 100) = 100、100 + 0.2 × (120 − 100) = 104、…
    forecasts = exponential_smoothing(DEMAND, alpha=0.2, initial=100)
    assert forecasts.tolist() == pytest.approx([100, 100, 104, 105.2, 110.16])


def test_αが1なら予測は前の期の実績() -> None:
    forecasts = exponential_smoothing(DEMAND, alpha=1, initial=90)
    assert forecasts.tolist() == [90, 100, 120, 110, 130]


def test_αが0なら予測は最初の値のまま() -> None:
    forecasts = exponential_smoothing(DEMAND, alpha=0, initial=90)
    assert forecasts.tolist() == [90] * 5


@pytest.mark.parametrize("alpha", [-0.1, 1.1])
def test_αは0以上1以下(alpha: float) -> None:
    with pytest.raises(ValueError, match="0 以上 1 以下"):
        exponential_smoothing(DEMAND, alpha, initial=100)


def test_最小二乗法の直線の傾きと切片() -> None:
    # 期を 0, 1, 2, 3 とすると、y = 103 + 8x
    slope, intercept = linear_trend(DEMAND)
    assert slope == pytest.approx(8)
    assert intercept == pytest.approx(103)


def test_割り切れない傾きも求める() -> None:
    slope, intercept = linear_trend([1, 2, 4])
    assert slope == pytest.approx(1.5)
    assert intercept == pytest.approx(5 / 6)


def test_実績が2つなら2点を通る直線() -> None:
    slope, intercept = linear_trend([100, 120])
    assert (slope, intercept) == pytest.approx((20, 100))


def test_実績が1つでは直線を引けない() -> None:
    with pytest.raises(ValueError, match="2 つ以上"):
        linear_trend([100])


def test_平均絶対偏差は誤差の大きさの平均() -> None:
    assert mean_absolute_deviation([100, 120, 110], [110, 110, 110]) == pytest.approx(
        20 / 3
    )


def test_実績と予測の数が違えば比べられない() -> None:
    with pytest.raises(ValueError, match="数が違う"):
        mean_absolute_deviation([100, 120], [110])


def test_流動数曲線は受入と払出の累計と仕掛の数() -> None:
    received, issued, in_process = cumulative_flow([30, 20, 25], [10, 25, 20])
    assert received.tolist() == [30, 50, 75]
    assert issued.tolist() == [10, 35, 55]
    assert in_process.tolist() == [20, 15, 20]


def test_受け入れた分を全部払い出せば仕掛は0() -> None:
    _, _, in_process = cumulative_flow([10, 5], [10, 5])
    assert in_process.tolist() == [0, 0]


def test_払出の累計は受入の累計を超えない() -> None:
    with pytest.raises(ValueError, match="払出の累計が、受入の累計を超える"):
        cumulative_flow([10, 10], [5, 20])


def test_受入と払出の期の数は同じ() -> None:
    with pytest.raises(ValueError, match="数が違う"):
        cumulative_flow([10, 10], [5])


def test_工場の需要の実績を読み込む() -> None:
    demand = load_demand("A")
    assert demand.shape == (24,)
    assert demand[:3].tolist() == [395, 422, 473]
    assert demand.dtype == np.int64


@pytest.mark.parametrize("product", ["D", "month"])
def test_ない製品の需要は読み込めない(product: str) -> None:
    with pytest.raises(ValueError, match=f"製品 {product} の需要がない"):
        load_demand(product)
