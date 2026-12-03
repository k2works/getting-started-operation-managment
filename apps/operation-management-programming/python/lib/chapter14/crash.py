"""CPM。費用をかけて作業を縮め、全体の所要時間を短くする。"""

from dataclasses import dataclass, replace
from itertools import combinations

from lib.chapter14.pert import Activity, critical_path, project_duration


@dataclass(frozen=True)
class Crash:
    """作業を縮められる限界（最短の所要時間）と、1 日縮めるのにかかる費用。"""

    min_duration: int
    cost_per_day: int

    def __post_init__(self) -> None:
        if self.min_duration < 0:
            raise ValueError("最短の所要時間は 0 以上でなければならない")
        if self.cost_per_day < 0:
            raise ValueError("1 日あたりの費用は 0 以上でなければならない")


def _shorten(
    activities: dict[str, Activity], names: tuple[str, ...]
) -> dict[str, Activity]:
    """names の作業を、それぞれ 1 日ずつ縮めた計画を返す。"""
    return activities | {
        name: replace(activities[name], duration=activities[name].duration - 1)
        for name in names
    }


def crash_schedule(
    activities: dict[str, Activity], crashes: dict[str, Crash], target: int
) -> tuple[dict[str, Activity], int]:
    """全体の所要時間が target 日になるまで、1 日ずつ最も安く縮める。

    1 日ごとに、まだ縮められるクリティカルパスの作業の組のうち、全体が 1 日
    短くなる組で、費用の合計が最も小さいものを縮める。縮めた計画と費用を返す。
    """
    plan, total = activities, 0
    while project_duration(plan) > target:
        candidates = [
            name
            for name in critical_path(plan)
            if name in crashes and plan[name].duration > crashes[name].min_duration
        ]
        best: tuple[int, dict[str, Activity]] | None = None
        for size in range(1, len(candidates) + 1):
            for names in combinations(candidates, size):
                trial = _shorten(plan, names)
                cost = sum(crashes[name].cost_per_day for name in names)
                shorter = project_duration(trial) < project_duration(plan)
                if shorter and (best is None or cost < best[0]):
                    best = (cost, trial)
        if best is None:
            raise ValueError(f"{target} 日までは短くできない")
        total += best[0]
        plan = best[1]
    return plan, total
