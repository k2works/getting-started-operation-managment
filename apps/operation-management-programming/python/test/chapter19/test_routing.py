import pytest

from lib.chapter19.routing import route_length, savings, savings_routes

DEPOT = (0.0, 0.0)
STORES = {"P": (3.0, 0.0), "Q": (3.0, 4.0), "R": (-3.0, 0.0)}
DEMANDS = {"P": 2, "Q": 3, "R": 4}


def test_節約距離は別々に回るより一緒に回って短くなる距離() -> None:
    # P と Q: 3 + 5 − 4 = 4。Q と R: 5 + 3 − √52。P と R は 0 なので外す
    assert savings(DEPOT, STORES) == [
        (pytest.approx(4), "P", "Q"),
        (pytest.approx(8 - 52**0.5), "Q", "R"),
    ]


def test_ルートの距離は配送センターを出て戻るまで() -> None:
    assert route_length(DEPOT, STORES, ["P", "Q"]) == pytest.approx(3 + 4 + 5)
    assert route_length(DEPOT, STORES, []) == 0


def test_節約距離の大きい組から積載量の中でつなぐ() -> None:
    assert savings_routes(DEPOT, STORES, DEMANDS, capacity=5) == [["P", "Q"], ["R"]]


def test_積載量が大きければ1つのルートにつながる() -> None:
    assert savings_routes(DEPOT, STORES, DEMANDS, capacity=9) == [["P", "Q", "R"]]


def test_つなぐときはルートの向きをそろえる() -> None:
    # Q-S → [Q, S]、P-S → [Q, S, P]、Q-R は Q が先頭なので、逆向きにして R を足す
    stores = STORES | {"S": (4.0, 2.0)}
    demands = DEMANDS | {"S": 1}
    routes = savings_routes(DEPOT, stores, demands, capacity=20)
    assert routes == [["P", "S", "Q", "R"]]


def test_積載量はどの配送先の量以上() -> None:
    with pytest.raises(ValueError, match="積載量"):
        savings_routes(DEPOT, STORES, DEMANDS, capacity=3)


def test_量のない配送先はつながない() -> None:
    with pytest.raises(ValueError, match="量"):
        savings_routes(DEPOT, STORES, {"P": 2, "Q": 3}, capacity=9)


def test_ルートの途中の配送先はつながない() -> None:
    # P-Q → [P, Q]、Q-S → [P, Q, S]。Q-R は Q がルートの途中なのでつながず、S-R でつなぐ
    stores = STORES | {"S": (1.0, 1.0)}
    demands = DEMANDS | {"S": 1}
    routes = savings_routes(DEPOT, stores, demands, capacity=10)
    assert routes == [["R", "S", "Q", "P"]]


def test_積載量はどの配送先の量と同じでもよい() -> None:
    routes = savings_routes(DEPOT, STORES, DEMANDS, capacity=4)
    assert sorted(routes) == [["P"], ["Q"], ["R"]]
