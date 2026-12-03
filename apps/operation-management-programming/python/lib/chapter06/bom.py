"""部品表（ストラクチャ型の行と、サマリー型への展開、低位レベルコード）。"""

from dataclasses import dataclass


class MrpError(ValueError):
    """部品表や資材所要量の計画が、計算できない。"""


@dataclass(frozen=True)
class BomLine:
    """部品表の 1 行。親の品目 1 個に、子の品目が quantity 個要る。"""

    parent: str
    child: str
    quantity: int

    def __post_init__(self) -> None:
        if self.quantity < 1:
            raise ValueError("個数は 1 以上でなければならない")
        if self.parent == self.child:
            raise ValueError("親と子が同じ行は作れない")


def summarize_bom(bom: list[BomLine], product: str) -> dict[str, int]:
    """ストラクチャ型の部品表から、製品 1 個に要る品目ごとの個数（サマリー型）を返す。

    段ごとに展開する。輪がなければ、子のある段の数は、部品表の行の数を超えない。
    """
    totals: dict[str, int] = {}
    level = {product: 1}
    for _ in range(len(bom) + 2):
        if not level:
            return totals
        next_level: dict[str, int] = {}
        for line in bom:
            if line.parent in level:
                count = level[line.parent] * line.quantity
                next_level[line.child] = next_level.get(line.child, 0) + count
                totals[line.child] = totals.get(line.child, 0) + count
        level = next_level
    raise MrpError("部品表が輪になっている")


def low_level_codes(bom: list[BomLine], product: str) -> dict[str, int]:
    """品目ごとの低位レベルコード（その品目が現れる最も深い段。製品は 0）を返す。"""
    codes = {product: 0}
    for _ in range(len(bom) + 2):
        changed = False
        for line in bom:
            if line.parent in codes and codes.get(line.child, -1) <= codes[line.parent]:
                codes[line.child] = codes[line.parent] + 1
                changed = True
        if not changed:
            return codes
    raise MrpError("部品表が輪になっている")
