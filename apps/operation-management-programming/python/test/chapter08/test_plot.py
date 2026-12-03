import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure

from lib.chapter08.plot import plot_inventory_simulation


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


def test_90日分の在庫を描く() -> None:
    stock = _lines(plot_inventory_simulation(95, 4))["Stock"]
    assert stock[0] == list(range(1, 91))
    assert stock[1][:5] == [130, 106, 90, 67, 40]


def test_発注点と安全在庫の水平線を引く() -> None:
    lines = _lines(plot_inventory_simulation(95, 4))
    assert lines["Reorder point"] == ([1, 90], [107, 107])
    assert lines["Safety stock"] == ([1, 90], [27, 27])


def test_題名にサービス率と安全在庫と売り逃しを書く() -> None:
    (ax,) = plot_inventory_simulation(95, 4).axes
    assert ax.get_title() == "Service 95%: safety stock 27, shortage 0 units"


def test_サービス率を下げると売り逃しが出る() -> None:
    (ax,) = plot_inventory_simulation(50, 4).axes
    assert ax.get_title() == "Service 50%: safety stock 0, shortage 64 units"


def test_軸の範囲は動かさない() -> None:
    for service, seed in [(50, 1), (99, 20)]:
        (ax,) = plot_inventory_simulation(service, seed).axes
        assert ax.get_xlim() == (1, 90)
        assert ax.get_ylim() == (0, 250)


def test_pyplotに図を残さない() -> None:
    plt.close("all")
    plot_inventory_simulation(95, 4)
    assert plt.get_fignums() == []
