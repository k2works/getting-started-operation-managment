from collections.abc import Callable

import pandas as pd
import pytest

from lib.chapter13.budget import (
    basic_stock_method,
    cross_ratio,
    department_indicators,
    gmroi,
    labor_productivity,
    load_departments,
    margin_contribution,
    percentage_variation_method,
    purchase_budget,
    stock_turnover,
)

SALES = pd.Series({"a": 600, "b": 400})
GROSS_PROFIT = pd.Series({"a": 120, "b": 160})
INVENTORY_RETAIL = pd.Series({"a": 200, "b": 400})
INVENTORY_COST = pd.Series({"a": 150, "b": 320})


def test_商品回転率は売上を平均在庫高の売価で割る() -> None:
    turnover = stock_turnover(SALES, INVENTORY_RETAIL)
    assert turnover.to_dict() == pytest.approx({"a": 3, "b": 1})


def test_GMROIは粗利益を平均在庫高の原価で割る() -> None:
    result = gmroi(GROSS_PROFIT, INVENTORY_COST)
    assert result.to_dict() == pytest.approx({"a": 0.8, "b": 0.5})


def test_交差比率は粗利益率と商品回転率の積() -> None:
    # a: 粗利益率 120 ÷ 600 = 0.2、商品回転率 3
    result = cross_ratio(GROSS_PROFIT, INVENTORY_RETAIL)
    assert result.to_dict() == pytest.approx({"a": 0.2 * 3, "b": 0.4 * 1})


@pytest.mark.parametrize("calculate", [stock_turnover, gmroi, cross_ratio])
def test_在庫高に0以下があれば割らない(
    calculate: Callable[[pd.Series, pd.Series], pd.Series],
) -> None:
    with pytest.raises(ValueError, match="在庫高"):
        calculate(SALES, pd.Series({"a": 200, "b": 0}))


def test_相乗積は売上構成比と粗利益率の積() -> None:
    # a: 構成比 0.6 × 粗利益率 0.2、b: 構成比 0.4 × 粗利益率 0.4
    contribution = margin_contribution(SALES, GROSS_PROFIT)
    assert contribution.to_dict() == pytest.approx({"a": 0.12, "b": 0.16})


def test_相乗積の合計は全体の粗利益率() -> None:
    contribution = margin_contribution(SALES, GROSS_PROFIT)
    assert contribution.sum() == pytest.approx(280 / 1000)


def test_基準在庫法は当月の売上に余分の在庫を足す() -> None:
    # 120 + (300 - 100)
    assert basic_stock_method(120, 300, 100) == pytest.approx(320)


def test_百分率変異法は平均在庫高を売上の変動の半分だけ動かす() -> None:
    # 300 × 1/2 × (1 + 120 ÷ 100)
    assert percentage_variation_method(120, 300, 100) == pytest.approx(330)


@pytest.mark.parametrize("method", [basic_stock_method, percentage_variation_method])
def test_平均どおりの月は月初在庫高が年間平均在庫高になる(
    method: Callable[[float, float, float], float],
) -> None:
    assert method(100, 300, 100) == pytest.approx(300)


@pytest.mark.parametrize("method", [basic_stock_method, percentage_variation_method])
def test_月平均売上高は正でなければならない(
    method: Callable[[float, float, float], float],
) -> None:
    with pytest.raises(ValueError, match="月平均売上高"):
        method(100, 300, 0)


def test_仕入高予算は売上と値下と月末在庫から月初在庫を引く() -> None:
    assert purchase_budget(1000, 400, 300, markdown=50) == pytest.approx(1150)
    assert purchase_budget(1000, 400, 300) == pytest.approx(1100)


def test_人時生産性は粗利益を総労働時間で割る() -> None:
    assert labor_productivity(60_000, 40) == pytest.approx(1500)


def test_総労働時間は正でなければならない() -> None:
    with pytest.raises(ValueError, match="労働時間"):
        labor_productivity(60_000, 0)


def test_店舗の部門別の表を読み込む() -> None:
    departments = load_departments()
    assert departments.index.tolist() == [
        "produce",
        "dairy",
        "bakery",
        "drinks",
        "snacks",
    ]
    assert departments["sales"].sum() == 149_910


def test_店舗の部門別の指標() -> None:
    table = department_indicators(load_departments())
    assert table.columns.tolist() == [
        "margin_rate",
        "turnover",
        "cross_ratio",
        "gmroi",
        "contribution",
    ]
    assert table.loc["dairy", "turnover"] == pytest.approx(3, abs=1e-3)
    assert table["cross_ratio"].idxmax() == "bakery"
    assert table["gmroi"].idxmin() == "snacks"
    assert table["contribution"].sum() == pytest.approx(51_240 / 149_910)


def test_在庫高は1未満でも正なら割り_小数の結果を返す() -> None:
    turnover = stock_turnover(
        pd.Series({"a": 3, "b": 1}), pd.Series({"a": 2, "b": 0.5})
    )
    assert turnover.to_dict() == pytest.approx({"a": 1.5, "b": 2})


def test_百分率変異法は小数の結果を返し_月平均が1未満でも計算する() -> None:
    assert percentage_variation_method(120, 301, 100) == pytest.approx(331.1)
    assert basic_stock_method(1, 3, 0.5) == pytest.approx(3.5)


def test_人時生産性は小数の結果を返し_労働時間が1未満でも計算する() -> None:
    assert labor_productivity(100, 40) == pytest.approx(2.5)
    assert labor_productivity(100, 0.5) == pytest.approx(200)
