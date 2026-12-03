"""工場のレイアウトの分析。P-Q 分析、フロムツーチャート、DI 分析。"""

from collections.abc import Mapping

import numpy as np
import pandas as pd

from lib.chapter11.pos import pareto_table


def pq_classify(
    volumes: pd.Series, product_limit: float, group_limit: float
) -> pd.DataFrame:
    """P-Q 分析。生産量の多い順の累積構成比で、向くレイアウトを分ける。

    累積構成比が product_limit 以下を製品別、group_limit 以下をグループ別、
    残りを機能別にする。
    """
    if not 0 < product_limit < group_limit < 1:
        raise ValueError("境界は 0 < 製品別の境界 < グループ別の境界 < 1 にする")
    if volumes.empty or (volumes < 0).any() or volumes.sum() <= 0:
        raise ValueError("生産量は 0 以上で、合計が正でなければならない")
    table = pareto_table(volumes).rename(columns={"sales": "quantity"})
    cumulative = table["cumulative"]
    table["layout"] = np.where(
        cumulative <= product_limit,
        "製品別",
        np.where(cumulative <= group_limit, "グループ別", "機能別"),
    )
    return table


def _check_moves(moves: pd.DataFrame, departments: list[str]) -> None:
    named = set(moves["from"]) | set(moves["to"])
    if not named <= set(departments) or (moves["quantity"] < 0).any():
        raise ValueError("運搬は、決めた部門の間で、運搬量が 0 以上でなければならない")


def from_to_chart(moves: pd.DataFrame, order: list[str]) -> pd.DataFrame:
    """フロムツーチャート。行が運搬の元、列が運搬の先の部門で、値が運搬量の合計。

    行と列は order（工程の順）に並べる。
    """
    _check_moves(moves, order)
    chart = moves.pivot_table(
        index="from", columns="to", values="quantity", aggfunc="sum", fill_value=0
    )
    return chart.reindex(index=order, columns=order, fill_value=0)


def reverse_flow(chart: pd.DataFrame) -> int:
    """工程の順に逆らう運搬量の合計。フロムツーチャートの対角線より下の合計。"""
    return int(np.tril(chart.to_numpy(), k=-1).sum())


def di_analysis(moves: pd.DataFrame, positions: Mapping[str, float]) -> pd.DataFrame:
    """DI 分析。部門の組ごとの運搬量（I）、距離（D）、その積を、積の大きい順に。"""
    _check_moves(moves, list(positions))
    table = moves.groupby(["from", "to"])["quantity"].sum().to_frame("intensity")
    table["distance"] = [
        abs(positions[end] - positions[start]) for start, end in table.index
    ]
    table["di"] = table["intensity"] * table["distance"]
    return table.sort_values("di", ascending=False, kind="stable")
