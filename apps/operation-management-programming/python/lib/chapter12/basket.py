"""バスケット分析。一緒に買われる品目の組の、支持度・信頼度・リフト値。"""

from itertools import permutations

import pandas as pd


def basket_table(pos: pd.DataFrame) -> pd.DataFrame:
    """レシートを行、品目を列にし、その品目を買ったかどうか（真偽値）を並べた表。"""
    return pd.crosstab(pos["receipt"], pos["item"]) > 0


def basket_metrics(baskets: pd.DataFrame, x: str, y: str) -> dict[str, float]:
    """「x を買った客は y も買う」の支持度・信頼度・リフト値。"""
    if x == y or x not in baskets or y not in baskets:
        raise ValueError("品目は、表にある違う 2 品目にする")
    support = (baskets[x] & baskets[y]).mean()
    confidence = support / baskets[x].mean()
    lift = confidence / baskets[y].mean()
    return {"support": support, "confidence": confidence, "lift": lift}


def association_rules(baskets: pd.DataFrame, min_support: float) -> pd.DataFrame:
    """支持度が min_support 以上の品目の組を、リフト値の高い順に並べた表。"""
    if not 0 < min_support <= 1:
        raise ValueError("最小支持度は 0 より大きく 1 以下にする")
    rows = [
        (x, y, *basket_metrics(baskets, x, y).values())
        for x, y in permutations(baskets.columns, 2)
    ]
    rules = pd.DataFrame(rows, columns=["x", "y", "support", "confidence", "lift"])
    kept = rules[rules["support"] >= min_support]
    ordered = kept.sort_values("lift", ascending=False, kind="stable")
    return ordered.reset_index(drop=True)
