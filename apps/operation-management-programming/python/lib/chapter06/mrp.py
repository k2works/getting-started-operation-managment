"""資材所要量計画（MRP）。総所要量 → 正味所要量 → ロットまとめ → 先行計算。"""

from dataclasses import dataclass

from lib.chapter06.bom import BomLine, MrpError, low_level_codes


@dataclass(frozen=True)
class Item:
    """品目。リードタイムは期の数、ロットは発注の単位、手持ちは最初の期の前の在庫。"""

    name: str
    lead_time: int
    lot_size: int = 1
    on_hand: int = 0

    def __post_init__(self) -> None:
        if self.lead_time < 0:
            raise ValueError("リードタイムは 0 以上でなければならない")
        if self.lot_size < 1:
            raise ValueError("ロットは 1 以上でなければならない")
        if self.on_hand < 0:
            raise ValueError("手持ちは 0 以上でなければならない")


@dataclass(frozen=True)
class MrpRecord:
    """1 つの品目の、期ごとの計画。"""

    gross: list[int]
    net: list[int]
    receipts: list[int]
    releases: list[int]


def mrp_record(gross: list[int], item: Item) -> MrpRecord:
    """総所要量から、正味所要量・計画受入（ロットまとめ）・計画発注（先行計算）を求める。"""
    inventory = item.on_hand
    net = []
    receipts = []
    for required in gross:
        shortage = max(required - inventory, 0)
        lots, remainder = divmod(shortage, item.lot_size)
        if remainder > 0:
            lots += 1
        receipt = lots * item.lot_size
        inventory += receipt - required
        net.append(shortage)
        receipts.append(receipt)
    if sum(receipts[: item.lead_time]) > 0:
        raise MrpError(f"{item.name} の発注が、計画の最初の期より前に要る")
    releases = receipts[item.lead_time :] + [0] * item.lead_time
    return MrpRecord(gross, net, receipts, releases)


def plan(
    items: dict[str, Item], bom: list[BomLine], product: str, demand: list[int]
) -> dict[str, MrpRecord]:
    """製品の期ごとの需要から、部品表のすべての品目の計画を返す。

    低位レベルコードの浅い順に計画し、親の計画発注 × 個数を、子の総所要量に足す。
    """
    codes = low_level_codes(bom, product)
    gross = {name: [0] * len(demand) for name in codes}
    gross[product] = list(demand)
    records: dict[str, MrpRecord] = {}
    for level in range(max(codes.values()) + 1):
        for name, code in codes.items():
            if code != level:
                continue
            if name not in items:
                raise MrpError(f"品目 {name} の情報がない")
            records[name] = mrp_record(gross[name], items[name])
            _add_to_children(gross, bom, name, records[name].releases)
    return records


def _add_to_children(
    gross: dict[str, list[int]], bom: list[BomLine], parent: str, releases: list[int]
) -> None:
    """親の計画発注 × 個数を、子の総所要量に足す。"""
    for line in bom:
        if line.parent == parent:
            for period, release in enumerate(releases):
                gross[line.child][period] += release * line.quantity
