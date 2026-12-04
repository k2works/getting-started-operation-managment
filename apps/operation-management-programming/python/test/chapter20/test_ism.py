from dataclasses import FrozenInstanceError

import pytest

from lib.chapter20.ism import BasketFactors, basket_value, sensitivity

# 20 売場を通り、4 割に立ち寄り、半分の商品を見て、3 割を買い、1.5 個、200 円
FACTORS = BasketFactors(20, 0.4, 0.5, 0.3, 1.5, 200)


def test_客単価は6つの要素の掛け算() -> None:
    assert basket_value(FACTORS) == pytest.approx(360)


def test_要素は変更できない() -> None:
    with pytest.raises(FrozenInstanceError):
        FACTORS.stop_rate = 0.5  # type: ignore[misc]


@pytest.mark.parametrize(
    ("name", "value"),
    [
        ("path_length", -1),
        ("stop_rate", 1.1),
        ("view_rate", -0.1),
        ("purchase_rate", 2),
        ("items", -1),
        ("unit_price", -1),
    ],
)
def test_率は0から1_ほかは0以上(name: str, value: float) -> None:
    values = {
        "path_length": 20,
        "stop_rate": 0.4,
        "view_rate": 0.5,
        "purchase_rate": 0.3,
        "items": 1.5,
        "unit_price": 200,
    }
    with pytest.raises(ValueError, match=name):
        BasketFactors(**(values | {name: value}))


def test_感度は1つの要素を上げたときの客単価の増え方() -> None:
    # 立寄率 0.4 → 0.5 は 1.25 倍、買上率 0.3 → 0.4 は 4/3 倍
    assert sensitivity(FACTORS, "stop_rate", 0.1) == pytest.approx(90)
    assert sensitivity(FACTORS, "purchase_rate", 0.1) == pytest.approx(120)


def test_感度で率が1を超えるならエラー() -> None:
    with pytest.raises(ValueError, match="stop_rate"):
        sensitivity(FACTORS, "stop_rate", 0.7)


def test_感度は6つの要素の名前だけ() -> None:
    with pytest.raises(ValueError, match="要素"):
        sensitivity(FACTORS, "price", 10)


def test_率は0でもよい() -> None:
    assert basket_value(BasketFactors(20, 0, 0.5, 0.3, 1.5, 200)) == 0
