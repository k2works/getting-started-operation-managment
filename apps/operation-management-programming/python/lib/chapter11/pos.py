"""POS データの分析。品目別の売上、パレート図の表、ABC 分析、PI 値。"""

from pathlib import Path

import numpy as np
import pandas as pd

POS_PATH = Path(__file__).resolve().parents[2] / "data" / "store_pos.csv"
ITEMS_PATH = Path(__file__).resolve().parents[2] / "data" / "store_items.csv"


def load_pos() -> pd.DataFrame:
    """架空の店舗の、2025 年 11 月の POS の明細。1 行が、レシートの 1 品目。"""
    return pd.read_csv(POS_PATH, dtype={"member": "string"})


def load_items() -> pd.DataFrame:
    """架空の店舗の商品表。品目を行の名前（index）にし、部門・売価・原価を持つ。"""
    return pd.read_csv(ITEMS_PATH, index_col="item")


def item_sales(pos: pd.DataFrame) -> pd.Series:
    """品目別の売上（金額の合計）を、多い順に並べる。"""
    return pos.groupby("item")["amount"].sum().sort_values(ascending=False)


def pareto_table(sales: pd.Series) -> pd.DataFrame:
    """売上の多い順に、売上・構成比・累積構成比を並べた表。"""
    if sales.empty or (sales < 0).any() or sales.sum() <= 0:
        raise ValueError("売上は 0 以上で、合計が正でなければならない")
    ordered = sales.sort_values(ascending=False)
    total = ordered.sum()
    return pd.DataFrame(
        {
            "sales": ordered,
            "share": ordered / total,
            "cumulative": ordered.cumsum() / total,
        }
    )


def abc_classify(sales: pd.Series, a_limit: float, b_limit: float) -> pd.DataFrame:
    """累積構成比が a_limit 以下を A、b_limit 以下を B、残りを C にする。"""
    if not 0 < a_limit < b_limit < 1:
        raise ValueError("境界は 0 < A の境界 < B の境界 < 1 にする")
    table = pareto_table(sales)
    cumulative = table["cumulative"]
    table["rank"] = np.where(
        cumulative <= a_limit, "A", np.where(cumulative <= b_limit, "B", "C")
    )
    return table


def pi_value(pos: pd.DataFrame, column: str = "quantity") -> pd.Series:
    """PI 値。客数（レシートの数）1,000 人あたりの、品目別の販売数量か金額。"""
    if column not in ("quantity", "amount"):
        raise ValueError("PI 値は、数量か金額（quantity か amount）で求める")
    customers = pos["receipt"].nunique()
    return pos.groupby("item")[column].sum() / customers * 1000
