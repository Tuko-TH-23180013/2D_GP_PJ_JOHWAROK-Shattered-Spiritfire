"""보상 생성과 수령을 분리한다. 후보는 상자 생성 때 결정하며 재열기로 바뀌지 않는다."""
from dataclasses import dataclass


@dataclass(eq=False)
class RewardChest:
    kind: str
    choices: tuple
    x: float
    y: float = 100
    claimed: bool = False
    selected: int | None = None
    delivered_drop: object | None = None
    opened: bool = False  # First interaction; independent of claim/receipt.

    @property
    def received(self):
        return self.claimed and (self.kind == 'ability' or
                                (self.delivered_drop is not None and self.delivered_drop.consumed))

    def claim(self, game):
        gear = game.gear
        if self.claimed or gear.chest_open is not self or self.selected is None:
            return False
        if not 0 <= self.selected < len(self.choices):
            return False
        chosen = self.choices[self.selected]
        self.opened = True
        if self.kind == 'ability':
            if gear.special_claimed:
                return False
            game.abilities.owned.add(chosen)
            game.abilities.equip(chosen)
            gear.special_claimed = True
        else:
            drop = gear.add_drop(chosen, game.player, 'chest')
            self.delivered_drop = drop
            # 중복도 빈 슬롯이 있으면 바로 장착한다.
            if None in gear.equipment.slots:
                gear.take(drop, game.player)
        self.claimed = True
        gear.chest_open = None
        gear.reset_hold()
        return True
