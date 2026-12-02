def productivity(output: int, inputs: int) -> float:
    """生産性 = 産出量 ÷ 投入量 を返す。投入量 1 単位当たりの産出量。"""
    if inputs <= 0:
        raise ValueError("投入量は 0 より大きくなければならない")
    if output < 0:
        raise ValueError("産出量は 0 以上でなければならない")
    return output / inputs


def yield_rate(output: int, material: int) -> float:
    """歩留り = 製品の量 ÷ 投入した主原材料の量 を返す。1 を超えない。"""
    if output > material:
        raise ValueError("製品の量は、投入した材料の量を超えられない")
    return productivity(output, material)


def operating_rate(operating: int, available: int) -> float:
    """稼働率 = 稼働した時間 ÷ 利用できる時間 を返す。1 を超えない。"""
    if operating > available:
        raise ValueError("稼働した時間は、利用できる時間を超えられない")
    return productivity(operating, available)
