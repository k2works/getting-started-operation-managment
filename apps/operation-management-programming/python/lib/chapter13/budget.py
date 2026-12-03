"""商品予算計画。在庫の効率の指標、月初在庫高、仕入高予算、人時生産性。"""

from pathlib import Path

import pandas as pd

DEPARTMENTS_PATH = (
    Path(__file__).resolve().parents[2] / "data" / "store_departments.csv"
)


def load_departments() -> pd.DataFrame:
    """架空の店舗の、2025 年 11 月の部門別の売上・粗利益・平均在庫高（売価と原価）。"""
    return pd.read_csv(DEPARTMENTS_PATH, index_col="department")


def _check_inventory(inventory: pd.Series) -> None:
    if (inventory <= 0).any():
        raise ValueError("在庫高は正でなければならない")


def stock_turnover(sales: pd.Series, inventory_retail: pd.Series) -> pd.Series:
    """部門ごとの商品回転率 = 売上高 ÷ 平均在庫高（売価）。"""
    _check_inventory(inventory_retail)
    return sales / inventory_retail


def gmroi(gross_profit: pd.Series, inventory_cost: pd.Series) -> pd.Series:
    """部門ごとの GMROI = 粗利益 ÷ 平均在庫高（原価）。"""
    _check_inventory(inventory_cost)
    return gross_profit / inventory_cost


def cross_ratio(gross_profit: pd.Series, inventory_retail: pd.Series) -> pd.Series:
    """部門ごとの交差比率 = 粗利益率 × 商品回転率 = 粗利益 ÷ 平均在庫高（売価）。"""
    _check_inventory(inventory_retail)
    return gross_profit / inventory_retail


def margin_contribution(sales: pd.Series, gross_profit: pd.Series) -> pd.Series:
    """相乗積 = 売上構成比 × 粗利益率。合計すると、全体の粗利益率になる。"""
    return sales / sales.sum() * (gross_profit / sales)


def department_indicators(departments: pd.DataFrame) -> pd.DataFrame:
    """部門ごとの粗利益率・商品回転率・交差比率・GMROI・相乗積の表。"""
    sales = departments["sales"]
    profit = departments["gross_profit"]
    retail = departments["inventory_retail"]
    return pd.DataFrame(
        {
            "margin_rate": profit / sales,
            "turnover": stock_turnover(sales, retail),
            "cross_ratio": cross_ratio(profit, retail),
            "gmroi": gmroi(profit, departments["inventory_cost"]),
            "contribution": margin_contribution(sales, profit),
        }
    )


def _check_monthly_average(monthly_average_sales: float) -> None:
    if monthly_average_sales <= 0:
        raise ValueError("月平均売上高は正でなければならない")


def basic_stock_method(
    month_sales: float, annual_average_inventory: float, monthly_average_sales: float
) -> float:
    """基準在庫法の月初在庫高 = 当月売上高 + (年間平均在庫高 − 月平均売上高)。"""
    _check_monthly_average(monthly_average_sales)
    return month_sales + (annual_average_inventory - monthly_average_sales)


def percentage_variation_method(
    month_sales: float, annual_average_inventory: float, monthly_average_sales: float
) -> float:
    """百分率変異法の月初在庫高 = 年間平均在庫高 × 1/2 × (1 + 当月 ÷ 月平均)。"""
    _check_monthly_average(monthly_average_sales)
    ratio = month_sales / monthly_average_sales
    return annual_average_inventory * (1 + ratio) / 2


def purchase_budget(
    sales: float, end_inventory: float, start_inventory: float, markdown: float = 0
) -> float:
    """仕入高予算 = 売上高予算 + 値下高予算 + 月末在庫高 − 月初在庫高（売価）。"""
    return sales + markdown + end_inventory - start_inventory


def labor_productivity(gross_profit: float, labor_hours: float) -> float:
    """人時生産性 = 粗利益 ÷ 総労働時間。"""
    if labor_hours <= 0:
        raise ValueError("総労働時間は正でなければならない")
    return gross_profit / labor_hours
