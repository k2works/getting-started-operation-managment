"""ラインバランシング（サイクルタイム、編成効率、作業の工程への割り付け）。時間は秒。"""


def cycle_time(available: int, output: int) -> float:
    """サイクルタイム = 稼働時間 ÷ 生産量 を返す。製品 1 個を送り出す間隔。"""
    if output <= 0:
        raise ValueError("生産量は 1 以上でなければならない")
    return available / output


def line_efficiency(task_times: list[int], stations: int, cycle: float) -> float:
    """編成効率 = 作業時間の合計 ÷ (工程の数 × サイクルタイム) を返す。"""
    if stations <= 0 or cycle <= 0:
        raise ValueError("工程の数とサイクルタイムは 0 より大きくなければならない")
    return sum(task_times) / (stations * cycle)


def balance_loss_rate(task_times: list[int], stations: int, cycle: float) -> float:
    """バランスロス率 = 1 − 編成効率 を返す。"""
    return 1 - line_efficiency(task_times, stations, cycle)


def minimum_stations(task_times: list[int], cycle: int) -> int:
    """理論上の最小の工程の数（作業時間の合計 ÷ サイクルタイム の切り上げ）を返す。"""
    total = sum(task_times)
    stations = 0
    while stations * cycle < total:
        stations += 1
    return stations


def _is_ready(
    name: str, predecessors: dict[str, list[str]], assigned: list[str]
) -> bool:
    """先行する作業が、すべて割り付け済みか。"""
    for before in predecessors.get(name, []):
        if before not in assigned:
            return False
    return True


def _longest_fit(
    times: dict[str, int],
    predecessors: dict[str, list[str]],
    assigned: list[str],
    remaining: int,
) -> str | None:
    """割り付けられる作業のうち、最も長いものを返す。なければ None。"""
    best: str | None = None
    for name, time in times.items():
        if name in assigned or time > remaining:
            continue
        if not _is_ready(name, predecessors, assigned):
            continue
        if best is None or time > times[best]:
            best = name
    return best


def assign_stations(
    times: dict[str, int], predecessors: dict[str, list[str]], cycle: int
) -> list[list[str]]:
    """作業を、工程に割り付ける。工程ごとに、先行する作業が済んだ作業のうち、
    残りの時間に入る最も長い作業を選ぶことを、入らなくなるまで繰り返す。"""
    for task, time in times.items():
        if time > cycle:
            raise ValueError(f"作業 {task} の時間が、サイクルタイムより長い")
    assigned: list[str] = []
    stations: list[list[str]] = []
    while len(assigned) < len(times):
        station: list[str] = []
        remaining = cycle
        name = _longest_fit(times, predecessors, assigned, remaining)
        if name is None:
            raise ValueError("先行する作業が見つからない作業がある")
        while name is not None:
            station.append(name)
            assigned.append(name)
            remaining -= times[name]
            name = _longest_fit(times, predecessors, assigned, remaining)
        stations.append(station)
    return stations
