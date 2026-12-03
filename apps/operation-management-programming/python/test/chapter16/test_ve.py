import pandas as pd
import pytest

from lib.chapter16.ve import (
    function_evaluation,
    improvement_pattern,
    value_index,
    ve_targets,
)

WEIGHTS = pd.Series({"light": 40, "support": 30, "adjust": 20, "look": 10})
COSTS = pd.Series({"light": 450, "support": 400, "adjust": 150, "look": 200})


def test_価値は機能をコストで割る() -> None:
    assert value_index(300, 400) == 0.75
    assert value_index(0, 400) == 0


@pytest.mark.parametrize(("evaluation", "cost"), [(300, 0), (-1, 400)])
def test_コストは正_機能評価値は0以上(evaluation: float, cost: float) -> None:
    with pytest.raises(ValueError, match="コスト"):
        value_index(evaluation, cost)


@pytest.mark.parametrize(
    ("after", "pattern"),
    [
        ((100, 80), "機能を保ちコストを下げる"),
        ((120, 100), "機能を上げコストを保つ"),
        ((120, 80), "機能を上げコストを下げる"),
        ((150, 110), "コストを少し上げ機能を大きく上げる"),
        ((110, 120), "価値が上がらない"),
        ((100, 100), "価値が上がらない"),
        ((90, 60), "必要な機能を下げている"),
    ],
)
def test_価値を上げる4つの型(after: tuple[float, float], pattern: str) -> None:
    assert improvement_pattern((100, 100), after) == pattern


def test_機能評価値は目標コストを重要度の比で分ける() -> None:
    evaluations = function_evaluation(WEIGHTS, target_cost=1000)
    assert evaluations.to_dict() == {
        "light": 400,
        "support": 300,
        "adjust": 200,
        "look": 100,
    }


@pytest.mark.parametrize(
    ("weights", "target"),
    [
        (WEIGHTS, 0),
        (pd.Series(dtype=float), 1000),
        (pd.Series({"light": 1, "look": -1}), 1000),
        (pd.Series({"light": 0}), 1000),
    ],
)
def test_目標コストは正_重要度は0以上で合計が正(
    weights: pd.Series, target: float
) -> None:
    with pytest.raises(ValueError, match="目標コスト"):
        function_evaluation(weights, target)


def test_VEの対象はコスト低減の期待額の大きい順() -> None:
    table = ve_targets(function_evaluation(WEIGHTS, 1000), COSTS)
    assert list(table.index) == ["support", "look", "light", "adjust"]
    assert table.loc["look", "value"] == 0.5
    assert table["reduction"].tolist() == [100, 100, 50, -50]


@pytest.mark.parametrize(
    "costs",
    [
        COSTS.drop("look"),
        COSTS.replace(200, 0),
    ],
)
def test_機能が揃わないか_コストが正でなければ選ばない(costs: pd.Series) -> None:
    with pytest.raises(ValueError, match="コスト"):
        ve_targets(function_evaluation(WEIGHTS, 1000), costs)


def test_1より小さい値と重要度0の機能も計算する() -> None:
    assert value_index(1, 0.5) == 2
    weights = pd.Series({"light": 1, "look": 0})
    assert function_evaluation(weights, 1).to_dict() == {"light": 1, "look": 0}
    table = ve_targets(pd.Series({"look": 0.5}), pd.Series({"look": 0.5}))
    assert table["value"].tolist() == [1]
