"""設備総合効率。時間稼働率、性能稼働率、良品率と、ロスで削られる時間。"""


def time_availability(loading_time: float, downtime: float) -> float:
    """時間稼働率 = (負荷時間 − 停止時間) ÷ 負荷時間。"""
    if loading_time <= 0 or not 0 <= downtime <= loading_time:
        raise ValueError(
            "負荷時間は正、停止時間は 0 以上で負荷時間以下でなければならない"
        )
    return (loading_time - downtime) / loading_time


def performance_rate(cycle: float, processed: int, operating_time: float) -> float:
    """性能稼働率 = 基準サイクルタイム × 加工数 ÷ 稼働時間。"""
    net = cycle * processed
    if cycle <= 0 or processed < 0 or not 0 <= net <= operating_time:
        raise ValueError(
            "基準サイクルタイムは正、加工数は 0 以上で、"
            "基準の速さで作った時間は稼働時間以下でなければならない"
        )
    return net / operating_time


def quality_rate(good: int, processed: int) -> float:
    """良品率 = 良品の数 ÷ 加工数。"""
    if processed <= 0 or not 0 <= good <= processed:
        raise ValueError("加工数は正、良品は 0 個以上で加工数以下でなければならない")
    return good / processed


def overall_equipment_effectiveness(
    loading: float, downtime: float, cycle: float, processed: int, good: int
) -> float:
    """設備総合効率 = 時間稼働率 × 性能稼働率 × 良品率。"""
    operating = loading - downtime
    return (
        time_availability(loading, downtime)
        * performance_rate(cycle, processed, operating)
        * quality_rate(good, processed)
    )


def time_breakdown(
    loading: float, downtime: float, cycle: float, processed: int, good: int
) -> dict[str, float]:
    """負荷時間が、停止・性能・不良のロスで削られて残る時間。

    稼働時間（operating）、正味稼働時間（net）、価値稼働時間（value）を返す。
    """
    overall_equipment_effectiveness(loading, downtime, cycle, processed, good)
    return {
        "loading": loading,
        "operating": loading - downtime,
        "net": cycle * processed,
        "value": cycle * good,
    }
