"""VE（価値工学）。価値、価値を上げる型、機能評価値、対象の選定。"""

import pandas as pd


def value_index(evaluation: float, cost: float) -> float:
    """価値 = 機能（機能評価値）÷ コスト。"""
    if cost <= 0 or evaluation < 0:
        raise ValueError("コストは正、機能評価値は 0 以上でなければならない")
    return evaluation / cost


def improvement_pattern(before: tuple[float, float], after: tuple[float, float]) -> str:
    """（機能、コスト）の変化が、価値を上げる 4 つの型のどれにあたるか。"""
    (function_before, cost_before), (function_after, cost_after) = before, after
    if function_after < function_before:
        return "必要な機能を下げている"
    if value_index(function_after, cost_after) <= value_index(
        function_before, cost_before
    ):
        return "価値が上がらない"
    if function_after == function_before:
        return "機能を保ちコストを下げる"
    if cost_after == cost_before:
        return "機能を上げコストを保つ"
    if cost_after < cost_before:
        return "機能を上げコストを下げる"
    return "コストを少し上げ機能を大きく上げる"


def function_evaluation(weights: pd.Series, target_cost: float) -> pd.Series:
    """機能評価値。製品の目標コストを、機能の重要度の比で分ける。"""
    if target_cost <= 0 or weights.empty or (weights < 0).any() or weights.sum() <= 0:
        raise ValueError("目標コストは正、重要度は 0 以上で合計が正でなければならない")
    return weights / weights.sum() * target_cost


def ve_targets(evaluations: pd.Series, costs: pd.Series) -> pd.DataFrame:
    """機能ごとの価値（F ÷ C）とコスト低減の期待額（C − F）を、期待額の大きい順に。"""
    table = pd.DataFrame({"evaluation": evaluations, "cost": costs})
    if table.isna().any().any() or (table["cost"] <= 0).any():
        raise ValueError("機能評価値とコストの機能が揃い、コストが正でなければならない")
    table["value"] = table["evaluation"] / table["cost"]
    table["reduction"] = table["cost"] - table["evaluation"]
    return table.sort_values("reduction", ascending=False, kind="stable")
