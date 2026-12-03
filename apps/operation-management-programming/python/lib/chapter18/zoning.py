"""立地の法令の面積の基準。建ぺい率、容積率、大型の店舗の判定。

法令の基準の値は、改正で変わるので、判定の関数の引数（既定値つき）にする。
"""


def _check_site(area: float, site_area: float) -> None:
    if site_area <= 0 or area < 0:
        raise ValueError("敷地面積は正、面積は 0 以上でなければならない")


def building_coverage_ratio(building_area: float, site_area: float) -> float:
    """建ぺい率 = 建築面積 ÷ 敷地面積。"""
    _check_site(building_area, site_area)
    return building_area / site_area


def floor_area_ratio(total_floor_area: float, site_area: float) -> float:
    """容積率 = 延べ面積 ÷ 敷地面積。"""
    _check_site(total_floor_area, site_area)
    return total_floor_area / site_area


def fits_zoning(
    building_area: float,
    total_floor_area: float,
    site_area: float,
    coverage_limit: float,
    far_limit: float,
) -> bool:
    """建ぺい率と容積率が、どちらも上限以下か。"""
    if building_area > total_floor_area:
        raise ValueError("建築面積は延べ面積を超えない")
    coverage = building_coverage_ratio(building_area, site_area)
    far = floor_area_ratio(total_floor_area, site_area)
    return coverage <= coverage_limit and far <= far_limit


def _check_area(area: float) -> None:
    if area < 0:
        raise ValueError("面積は 0 以上でなければならない")


def needs_large_store_notice(store_area: float, threshold: float = 1000) -> bool:
    """店舗面積（㎡）が基準を超え、大規模小売店舗立地法の届出が要るか。"""
    _check_area(store_area)
    return store_area > threshold


def is_large_attraction_facility(floor_area: float, threshold: float = 10000) -> bool:
    """床面積（㎡）が基準を超え、大規模集客施設にあたるか。"""
    _check_area(floor_area)
    return floor_area > threshold
