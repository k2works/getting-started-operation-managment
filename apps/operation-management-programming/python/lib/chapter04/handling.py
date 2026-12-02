"""運搬の分析（活性示数）。"""


def average_activity_index(indices: list[int]) -> float:
    """平均活性示数 = 停滞の活性示数の合計 ÷ 停滞の数 を返す。活性示数は 0 から 4。"""
    if not indices:
        raise ValueError("停滞が 1 つもない")
    if min(indices) < 0 or max(indices) > 4:
        raise ValueError("活性示数は 0 から 4 でなければならない")
    return sum(indices) / len(indices)
