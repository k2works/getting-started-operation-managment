import pytest

from lib.chapter20.display import allocate_facings, display_zone


@pytest.mark.parametrize(
    ("height", "zone"),
    [
        (50, "範囲外"),
        (60, "有効陳列範囲"),
        (75, "ゴールデンゾーン"),
        (135, "ゴールデンゾーン"),
        (150, "有効陳列範囲"),
        (170, "有効陳列範囲"),
        (180, "範囲外"),
    ],
)
def test_床からの高さで陳列の範囲を分ける(height: float, zone: str) -> None:
    assert display_zone(height) == zone


def test_範囲の高さは引数で変えられる() -> None:
    assert display_zone(80, golden=(85, 125)) == "有効陳列範囲"


@pytest.mark.parametrize(
    ("effective", "golden"), [((60, 170), (50, 135)), ((170, 60), (75, 135))]
)
def test_ゴールデンゾーンは有効陳列範囲の中(
    effective: tuple[float, float], golden: tuple[float, float]
) -> None:
    with pytest.raises(ValueError, match="範囲"):
        display_zone(100, effective, golden)


def test_フェイスは最低の数を配ってから売上の比で配り_端数は大きい順に足す() -> None:
    sales = {"tea": 500, "coffee": 300, "cocoa": 200}
    # 1 つずつ配り、残り 9 を比で 4.5・2.7・1.8 → 4・2・1。残り 2 を端数の大きい順に
    assert allocate_facings(sales, total=12) == {"tea": 5, "coffee": 4, "cocoa": 3}


def test_どの商品にも最低のフェイスを配る() -> None:
    sales = {"tea": 900, "coffee": 90, "cocoa": 10}
    assert allocate_facings(sales, total=10, minimum=2) == {
        "tea": 6,
        "coffee": 2,
        "cocoa": 2,
    }


def test_配ったフェイスの合計は棚のフェイスの数() -> None:
    sales = {"a": 7, "b": 7, "c": 7}
    assert sum(allocate_facings(sales, total=10).values()) == 10


@pytest.mark.parametrize(
    ("sales", "total"),
    [({"tea": 5, "coffee": 5}, 1), ({}, 5), ({"tea": -1, "coffee": 5}, 5)],
)
def test_フェイスが足りないか売上が正しくなければ配らない(
    sales: dict[str, float], total: int
) -> None:
    with pytest.raises(ValueError, match="フェイス"):
        allocate_facings(sales, total)
