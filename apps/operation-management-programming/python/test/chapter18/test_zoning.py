import pytest

from lib.chapter18.zoning import (
    building_coverage_ratio,
    fits_zoning,
    floor_area_ratio,
    is_large_attraction_facility,
    needs_large_store_notice,
)


def test_建ぺい率は建築面積を敷地面積で割る() -> None:
    assert building_coverage_ratio(120, 200) == 0.6


def test_容積率は延べ面積を敷地面積で割る() -> None:
    assert floor_area_ratio(360, 200) == 1.8


@pytest.mark.parametrize(
    ("building", "floor", "expected"),
    [(120, 360, True), (120, 400, True), (130, 360, False), (120, 410, False)],
)
def test_建ぺい率と容積率がどちらも上限以下なら建てられる(
    building: float, floor: float, expected: bool
) -> None:
    assert fits_zoning(building, floor, 200, coverage_limit=0.6, far_limit=2.0) is (
        expected
    )


@pytest.mark.parametrize(("area", "site"), [(120, 0), (-1, 200)])
def test_敷地面積は正_面積は0以上(area: float, site: float) -> None:
    with pytest.raises(ValueError, match="面積"):
        building_coverage_ratio(area, site)
    with pytest.raises(ValueError, match="面積"):
        floor_area_ratio(area, site)


def test_建築面積は延べ面積を超えない() -> None:
    with pytest.raises(ValueError, match="延べ面積"):
        fits_zoning(150, 100, 200, coverage_limit=0.6, far_limit=2.0)


@pytest.mark.parametrize(
    ("area", "expected"), [(999, False), (1000, False), (1001, True)]
)
def test_店舗面積が基準を超えると届出が要る(area: float, expected: bool) -> None:
    assert needs_large_store_notice(area) is expected


def test_届出の基準は引数で変えられる() -> None:
    assert needs_large_store_notice(600, threshold=500) is True


@pytest.mark.parametrize(("area", "expected"), [(10000, False), (10001, True)])
def test_床面積が基準を超えると大規模集客施設(area: float, expected: bool) -> None:
    assert is_large_attraction_facility(area) is expected


def test_面積の基準の判定は負の面積を受けない() -> None:
    with pytest.raises(ValueError, match="面積"):
        needs_large_store_notice(-1)
    with pytest.raises(ValueError, match="面積"):
        is_large_attraction_facility(-1)


def test_面積は0や1未満でもよい() -> None:
    assert building_coverage_ratio(0, 200) == 0
    assert floor_area_ratio(1, 0.5) == 2
    assert building_coverage_ratio(0.5, 1) == 0.5
    assert not needs_large_store_notice(0)
    assert not is_large_attraction_facility(0.5)


def test_平屋なら建築面積と延べ面積は同じでよい() -> None:
    assert fits_zoning(100, 100, 200, coverage_limit=0.6, far_limit=2.0)
