import matplotlib.pyplot as plt
import numpy as np
import pytest
from matplotlib.figure import Figure

from lib.chapter07.plot import plot_inventory_cost


def _lines(fig: Figure) -> dict[str, tuple[list[float], list[float]]]:
    """凡例の名前 -> (x の値, y の値)。"""
    (ax,) = fig.axes
    return {
        str(line.get_label()): (
            np.asarray(line.get_xdata()).tolist(),
            np.asarray(line.get_ydata()).tolist(),
        )
        for line in ax.lines
    }


def test_発注量を20から800まで20刻みで変えて費用の線を描く() -> None:
    lines = _lines(plot_inventory_cost(2000, 24))
    quantities = list(range(20, 801, 20))
    assert lines["Ordering cost"][0] == quantities
    assert lines["Ordering cost"][1][:2] == [120_000, 60_000]
    assert lines["Holding cost"][1][:2] == [1_200, 2_400]
    assert lines["Total cost"][1][:2] == [121_200, 62_400]


def test_発注の回数が割り切れない発注量でも費用を小数で描く() -> None:
    lines = _lines(plot_inventory_cost(2000, 24))
    # 発注量 140 個のとき、発注の回数は 1,200 ÷ 140 = 8.57… 回
    assert lines["Ordering cost"][1][6] == pytest.approx(17_142.857, abs=1e-3)


def test_経済的発注量に印を付ける() -> None:
    lines = _lines(plot_inventory_cost(2000, 24))
    assert lines["EOQ"] == ([200], [24_000])


def test_題名に経済的発注量と在庫費用を書く() -> None:
    (ax,) = plot_inventory_cost(2000, 24).axes
    assert ax.get_title() == "EOQ 200 units, total 24,000 yen/year"


def test_割り切れない経済的発注量は題名で丸める() -> None:
    (ax,) = plot_inventory_cost(3000, 24).axes
    assert ax.get_title() == "EOQ 245 units, total 29,394 yen/year"


def test_軸の範囲は動かさない() -> None:
    for order_cost, rate in [(500, 10), (8000, 40)]:
        (ax,) = plot_inventory_cost(order_cost, rate).axes
        assert ax.get_xlim() == (0, 800)
        assert ax.get_ylim() == (0, 100_000)


def test_pyplotに図を残さない() -> None:
    plt.close("all")
    plot_inventory_cost(2000, 24)
    assert plt.get_fignums() == []
