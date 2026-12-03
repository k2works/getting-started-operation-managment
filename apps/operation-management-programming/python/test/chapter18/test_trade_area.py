import numpy as np
import pytest

from lib.chapter18.trade_area import breaking_point, reilly_ratio, reilly_share_grid


def test_ライリーの法則は人口に比例し距離の2乗に反比例する() -> None:
    # A は人口 4 倍で、距離も 2 倍。引き付ける量は同じ
    assert reilly_ratio(400, 100, distance_a=20, distance_b=10) == 1
    assert reilly_ratio(400, 100, distance_a=10, distance_b=10) == 4


def test_商圏分岐点は人口の小さい都市の近くにある() -> None:
    assert breaking_point(400, 100, distance=30) == 20
    assert breaking_point(100, 100, distance=30) == 15


@pytest.mark.parametrize(
    "args", [(0, 100, 10, 10), (400, -1, 10, 10), (400, 100, 0, 10), (400, 100, 10, 0)]
)
def test_人口と距離は正(args: tuple[float, float, float, float]) -> None:
    with pytest.raises(ValueError, match="人口と距離"):
        reilly_ratio(*args)


@pytest.mark.parametrize("args", [(0, 100, 30), (400, 100, 0)])
def test_分岐点の人口と都市の間の距離は正(args: tuple[float, float, float]) -> None:
    with pytest.raises(ValueError, match="人口と距離"):
        breaking_point(*args)


def test_格子の点ごとにAへ向かう割合を求める() -> None:
    xs = np.array([0.0, 20.0, 30.0])
    ys = np.array([0.0])
    share = reilly_share_grid(400, 100, (0, 0), (30, 0), xs, ys)
    assert share.shape == (1, 3)
    assert share[0].tolist() == pytest.approx([1, 0.5, 0])


def test_格子の行は縦の座標_列は横の座標() -> None:
    xs = np.array([0.0, 30.0])
    ys = np.array([0.0, 40.0])
    share = reilly_share_grid(100, 100, (0, 0), (30, 0), xs, ys)
    assert share.shape == (2, 2)
    # (30, 40) は A から 50、B から 40
    assert share[1, 1] == pytest.approx(1 / (1 + (50 / 40) ** 2))


def test_2つの都市は別の場所になければならない() -> None:
    with pytest.raises(ValueError, match="都市"):
        reilly_share_grid(100, 100, (5, 5), (5, 5), np.array([0.0]), np.array([0.0]))


def test_人口と距離は1未満の正でもよく_比は割り切れなくてもよい() -> None:
    assert reilly_ratio(0.5, 1, 1, 1) == 0.5
    assert reilly_ratio(100, 400, 10, 10) == 0.25
    assert breaking_point(100, 100, 15) == 7.5


def test_軸の上にない都市でも格子の割合を求める() -> None:
    # A (1, 2) と B (7, 10) は人口が同じなので、真ん中 (4, 6) の割合は半分
    xs = np.array([1.0, 4.0, 7.0])
    ys = np.array([2.0, 6.0, 10.0])
    share = reilly_share_grid(100, 100, (1, 2), (7, 10), xs, ys)
    assert share[0, 0] == 1
    assert share[1, 1] == pytest.approx(0.5)
    assert share[2, 2] == 0
