"""配送のルート。セービング法（節約法）とルートの距離。"""

import math
from itertools import combinations, pairwise

Point = tuple[float, float]


def savings(depot: Point, stores: dict[str, Point]) -> list[tuple[float, str, str]]:
    """配送先の組ごとの節約距離 = d(センター, i) + d(センター, j) − d(i, j)。

    節約距離が正の組を、大きい順に（節約距離、i、j）で返す。
    """
    pairs = []
    for i, j in combinations(stores, 2):
        saving = (
            math.dist(depot, stores[i])
            + math.dist(depot, stores[j])
            - math.dist(stores[i], stores[j])
        )
        if saving > 0:
            pairs.append((saving, i, j))
    return sorted(pairs, key=lambda pair: pair[0], reverse=True)


def route_length(depot: Point, stores: dict[str, Point], route: list[str]) -> float:
    """センターを出て、route の順に配送先を回り、センターに戻る距離。"""
    if not route:
        return 0
    points = [depot, *(stores[name] for name in route), depot]
    return sum(math.dist(a, b) for a, b in pairwise(points))


def _ending_with(route: list[str], name: str) -> list[str] | None:
    """name が最後に来る向きのルート。name が端になければ None。"""
    if route[-1] == name:
        return route
    if route[0] == name:
        return route[::-1]
    return None


def savings_routes(
    depot: Point, stores: dict[str, Point], demands: dict[str, int], capacity: int
) -> list[list[str]]:
    """セービング法。配送先ごとのルートから始め、節約距離の大きい組から、
    2 つのルートの端どうしを、積載量を超えない限りつなぐ。
    """
    if set(demands) != set(stores):
        raise ValueError("配送先ごとに、量が 1 つずつなければならない")
    if any(demand > capacity for demand in demands.values()):
        raise ValueError("積載量は、どの配送先の量以上でなければならない")
    routes = [[name] for name in stores]
    for _, i, j in savings(depot, stores):
        route_i = next(route for route in routes if i in route)
        route_j = next(route for route in routes if j in route)
        if route_i is route_j:
            continue
        if sum(demands[name] for name in route_i + route_j) > capacity:
            continue
        front = _ending_with(route_i, i)
        back = _ending_with(route_j, j)
        if front is None or back is None:
            continue
        routes[routes.index(route_i)] = front + back[::-1]
        routes.remove(route_j)
    return routes
