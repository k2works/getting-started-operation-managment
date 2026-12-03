import matplotlib.pyplot as plt
import numpy as np
import pytest

from lib.chapter20.plot import RATE_GRID, plot_basket_value


def test_立寄率と買上率の格子ごとの客単価を色で塗る() -> None:
    ax = plot_basket_value(0.4, 0.3).axes[0]
    values = np.asarray(ax.get_images()[0].get_array())
    assert values.shape == (len(RATE_GRID), len(RATE_GRID))
    # 動線長 20・注目率 0.5・買上個数 1.5・商品単価 200 なので、客単価 = 3000 × 立寄率 × 買上率
    assert values[-1, -1] == pytest.approx(3000)
    assert values[0, 0] == pytest.approx(0)


def test_今の立寄率と買上率に印を付ける() -> None:
    ax = plot_basket_value(0.4, 0.3).axes[0]
    marker = ax.lines[0]
    assert np.asarray(marker.get_xdata()).tolist() == [0.4]
    assert np.asarray(marker.get_ydata()).tolist() == [0.3]


@pytest.mark.parametrize(
    ("stop_rate", "purchase_rate", "title"),
    [
        (0.4, 0.3, "Stop 0.4 x buy 0.3: basket 360 yen"),
        (0.8, 0.3, "Stop 0.8 x buy 0.3: basket 720 yen"),
    ],
)
def test_題名に率と客単価を書く(
    stop_rate: float, purchase_rate: float, title: str
) -> None:
    assert plot_basket_value(stop_rate, purchase_rate).axes[0].get_title() == title


def test_色の範囲は動かさない() -> None:
    for stop_rate, purchase_rate in [(0.1, 0.1), (0.9, 0.9)]:
        image = plot_basket_value(stop_rate, purchase_rate).axes[0].get_images()[0]
        assert image.get_clim() == (0, 3000)


def test_pyplotに図を残さない() -> None:
    plt.close("all")
    plot_basket_value(0.4, 0.3)
    assert plt.get_fignums() == []
