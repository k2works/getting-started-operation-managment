"""設備の信頼性と保全性。MTBF、MTTR、可用率、故障強度率、故障度数率。"""


def _per_count(total: float, count: int) -> float:
    if total < 0 or count <= 0:
        raise ValueError("時間は 0 以上、回数は正でなければならない")
    return total / count


def mtbf(operating_time: float, failures: int) -> float:
    """平均故障間動作時間（MTBF）= 動いた時間の合計 ÷ 故障の回数。"""
    return _per_count(operating_time, failures)


def mttr(repair_time: float, repairs: int) -> float:
    """平均修復時間（MTTR）= 修理にかかった時間の合計 ÷ 修理の回数。"""
    return _per_count(repair_time, repairs)


def availability(mean_up: float, mean_repair: float) -> float:
    """可用率 = MTBF ÷ (MTBF + MTTR)。"""
    if mean_up <= 0 or mean_repair < 0:
        raise ValueError("MTBF は正、MTTR は 0 以上でなければならない")
    return mean_up / (mean_up + mean_repair)


def _per_loading(amount: float, loading_time: float) -> float:
    if loading_time <= 0 or amount < 0:
        raise ValueError("負荷時間は正、故障の時間と回数は 0 以上でなければならない")
    return amount / loading_time


def failure_intensity(downtime: float, loading_time: float) -> float:
    """故障強度率 = 故障で止まった時間の合計 ÷ 負荷時間の合計（× 100 で %）。"""
    return _per_loading(downtime, loading_time)


def failure_frequency(failures: int, loading_time: float) -> float:
    """故障度数率 = 故障で止まった回数 ÷ 負荷時間の合計（× 100 で %）。"""
    return _per_loading(failures, loading_time)
