"""Independent reward groups. No terrain barriers or sequential spawning."""
class EncounterFlow:
    def __init__(self, zones, enemies):
        self.zones = zones
        self.completed = 0
        self.cleared = set()
        self.groups = []
        offset = 0
        for zone in zones:
            self.groups.append(tuple(enemies[offset:offset + len(zone.spawns)]))
            offset += len(zone.spawns)

    @property
    def finished(self):
        return self.completed == len(self.zones)

    def update(self, player, enemies, world):
        if player.hp <= 0:
            return []
        for index, group in enumerate(self.groups):
            if all(enemy.death_done for enemy in group):
                self.cleared.add(index)
        self.completed = len(self.cleared)
        return []
