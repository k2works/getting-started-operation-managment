"""RFM 分析。会員ごとの最新購買日・購買頻度・購買金額と、その段階の点。"""

import pandas as pd


def rfm_table(pos: pd.DataFrame, today: str) -> pd.DataFrame:
    """会員ごとの R（today までの日数）、F（来店の回数）、M（金額の合計）。"""
    if pd.to_datetime(pos["date"]).max() > pd.Timestamp(today):
        raise ValueError("基準日は、明細の最後の日以後にする")
    members = pos.dropna(subset=["member"])
    grouped = members.groupby("member").agg(
        last=("date", "max"),
        frequency=("receipt", "nunique"),
        monetary=("amount", "sum"),
    )
    recency = (pd.Timestamp(today) - pd.to_datetime(grouped["last"])).dt.days
    return pd.DataFrame(
        {
            "recency": recency,
            "frequency": grouped["frequency"],
            "monetary": grouped["monetary"],
        }
    )


def rfm_scores(table: pd.DataFrame, levels: int) -> pd.DataFrame:
    """R・F・M を、同じ人数ずつ levels 段階に分けた点。よいほど点が高い。"""
    if not 2 <= levels <= len(table):
        raise ValueError("段階の数は 2 以上、会員の数以下にする")
    labels = list(range(1, levels + 1))

    def score(values: pd.Series, ascending: bool) -> pd.Series:
        order = values.rank(method="first", ascending=ascending)
        return pd.qcut(order, levels, labels=labels).astype(int)

    return pd.DataFrame(
        {
            "R": score(table["recency"], ascending=False),
            "F": score(table["frequency"], ascending=True),
            "M": score(table["monetary"], ascending=True),
        }
    )
