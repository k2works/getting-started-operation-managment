import matplotlib.pyplot as plt
from matplotlib.figure import Figure
from matplotlib.patches import Rectangle

from lib.chapter01.plot import plot_yield


def _bars(fig: Figure) -> dict[str, tuple[float, float, float]]:
    """凡例の名前 -> (棒の中心の x, 下端, 高さ)。"""
    (ax,) = fig.axes
    found = {}
    for container in ax.containers:
        (bar,) = list(container)
        assert isinstance(bar, Rectangle)
        center = bar.get_x() + bar.get_width() / 2
        found[str(container.get_label())] = (center, bar.get_y(), bar.get_height())
    return found


def test_左に投入した材料を右に製品とロスを積む() -> None:
    bars = _bars(plot_yield(output=68, loss=12))
    assert bars == {
        "Material": (0, 0, 80),
        "Output": (1, 0, 68),
        "Loss": (1, 68, 12),
    }


def test_題名に歩留りを百分率で書く() -> None:
    (ax,) = plot_yield(output=68, loss=12).axes
    assert ax.get_title() == "Yield 85.0%"


def test_ロスが0でも高さ0のロスを描く() -> None:
    bars = _bars(plot_yield(output=50, loss=0))
    assert bars["Loss"] == (1, 50, 0)
    (ax,) = plot_yield(output=50, loss=0).axes
    assert ax.get_title() == "Yield 100.0%"


def test_縦軸は0から始まり材料の上に凡例の余白を取る() -> None:
    (ax,) = plot_yield(output=68, loss=12).axes
    assert ax.get_ylim() == (0, 80 * 1.25)


def test_製品が0でも描ける() -> None:
    (ax,) = plot_yield(output=0, loss=10).axes
    assert ax.get_title() == "Yield 0.0%"


def test_pyplotに図を残さない() -> None:
    plt.close("all")
    plot_yield(output=68, loss=12)
    assert plt.get_fignums() == []
