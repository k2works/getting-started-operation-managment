"""日程計画。ジョンソン法、ガントチャートの棒、フォワードとバックワード、余力。"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Bar:
    """ガントチャートの 1 本の棒。仕事 job を、機械 machine で start から end まで。"""

    job: str
    machine: int
    start: int
    end: int


def _check_jobs(jobs: dict[str, tuple[int, int]]) -> None:
    if not jobs or any(t < 0 for times in jobs.values() for t in times):
        raise ValueError("仕事は 1 つ以上で、時間は 0 以上でなければならない")


def johnson_order(jobs: dict[str, tuple[int, int]]) -> list[str]:
    """2 台の機械を同じ順に通る仕事の、総所要時間が最も短い順序（ジョンソン法）。

    前の機械の時間が後の機械以下の仕事を、前の機械の短い順に前へ並べ、
    残りの仕事を、後の機械の長い順に後ろへ並べる。
    """
    _check_jobs(jobs)
    front = [job for job, (first, second) in jobs.items() if first <= second]
    back = [job for job, (first, second) in jobs.items() if first > second]
    front_sorted = sorted(front, key=lambda job: jobs[job][0])
    back_sorted = sorted(back, key=lambda job: jobs[job][1], reverse=True)
    return front_sorted + back_sorted


def gantt_bars(order: list[str], jobs: dict[str, tuple[int, int]]) -> list[Bar]:
    """仕事を order の順に 2 台の機械に通したときの棒。前の機械の棒が先。"""
    _check_jobs(jobs)
    if any(job not in jobs for job in order):
        raise ValueError("並びに、仕事の表にない仕事がある")
    first_end = second_end = 0
    firsts: list[Bar] = []
    seconds: list[Bar] = []
    for job in order:
        first, second = jobs[job]
        firsts.append(Bar(job, 1, first_end, first_end + first))
        first_end += first
        start = max(first_end, second_end)
        seconds.append(Bar(job, 2, start, start + second))
        second_end = start + second
    return firsts + seconds


def makespan(order: list[str], jobs: dict[str, tuple[int, int]]) -> int:
    """総所要時間。後の機械が最後の仕事を終える時刻。"""
    return max((bar.end for bar in gantt_bars(order, jobs)), default=0)


def _check_steps(durations: list[int]) -> None:
    if any(d < 0 for d in durations):
        raise ValueError("工程の時間は 0 以上でなければならない")


def forward_schedule(durations: list[int], start: int) -> list[tuple[int, int]]:
    """フォワード: 開始日から、工程を前から順に積んだ（始まり、終わり）の並び。"""
    _check_steps(durations)
    schedule = []
    for duration in durations:
        schedule.append((start, start + duration))
        start += duration
    return schedule


def backward_schedule(durations: list[int], due: int) -> list[tuple[int, int]]:
    """バックワード: 納期から、工程を後ろから逆に積んだ（始まり、終わり）の並び。"""
    _check_steps(durations)
    return forward_schedule(durations, due - sum(durations))


def spare_capacity(loads: dict[str, int], capacity: int) -> dict[str, int]:
    """工程ごとの余力 = 能力 − 負荷。負なら、能力が足りない（負荷が多すぎる）。"""
    if capacity <= 0:
        raise ValueError("能力は正でなければならない")
    return {process: capacity - load for process, load in loads.items()}
