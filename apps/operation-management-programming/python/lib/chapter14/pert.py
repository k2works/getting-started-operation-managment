"""PERT。アローダイアグラムの結合点時刻、余裕、クリティカルパス。"""

from dataclasses import dataclass
from graphlib import TopologicalSorter


@dataclass(frozen=True)
class Activity:
    """作業。結合点 start から end へ向かう矢線で、duration 日かかる。"""

    start: int
    end: int
    duration: int

    def __post_init__(self) -> None:
        if self.duration < 0:
            raise ValueError("所要時間は 0 以上でなければならない")
        if self.start == self.end:
            raise ValueError("始まりと終わりの結合点が同じ作業は作れない")


def _node_order(activities: dict[str, Activity]) -> list[int]:
    """結合点を、前の作業がすべて先に来る順に並べる。輪があればエラー。"""
    graph: dict[int, set[int]] = {}
    for activity in activities.values():
        graph.setdefault(activity.start, set())
        graph.setdefault(activity.end, set()).add(activity.start)
    return list(TopologicalSorter(graph).static_order())


def earliest_times(activities: dict[str, Activity]) -> dict[int, int]:
    """最早結合点時刻。結合点に入る作業の、最早の終わりの最大。"""
    times: dict[int, int] = {}
    for node in _node_order(activities):
        times[node] = max(
            (times[a.start] + a.duration for a in activities.values() if a.end == node),
            default=0,
        )
    return times


def latest_times(activities: dict[str, Activity]) -> dict[int, int]:
    """最遅結合点時刻。結合点から出る作業の、最遅の始まりの最小。"""
    finish = project_duration(activities)
    times: dict[int, int] = {}
    for node in reversed(_node_order(activities)):
        times[node] = min(
            (times[a.end] - a.duration for a in activities.values() if a.start == node),
            default=finish,
        )
    return dict(sorted(times.items()))


def project_duration(activities: dict[str, Activity]) -> int:
    """全体の所要時間。最早結合点時刻の最大。"""
    return max(earliest_times(activities).values())


def total_floats(activities: dict[str, Activity]) -> dict[str, int]:
    """作業ごとの余裕 = 終わりの最遅結合点時刻 − 始まりの最早結合点時刻 − 所要時間。"""
    earliest = earliest_times(activities)
    latest = latest_times(activities)
    return {
        name: latest[a.end] - earliest[a.start] - a.duration
        for name, a in activities.items()
    }


def critical_path(activities: dict[str, Activity]) -> list[str]:
    """余裕が 0 の作業（ダミーを除く）を、始まりの早い順、名前の順に並べる。"""
    earliest = earliest_times(activities)
    floats = total_floats(activities)
    critical = [
        name for name, a in activities.items() if floats[name] == 0 and a.duration > 0
    ]
    return sorted(critical, key=lambda name: (earliest[activities[name].start], name))
