"""Equipment UI time, independent of world and ability timers."""
OPEN_SECONDS = .25
CLOSE_SECONDS = .15
SLIDE_PIXELS = 10
CHANGE_SECONDS = .35


class EquipmentPresentation:
    def __init__(self):
        self.progress = 0.0
        self.clock = 0.0
        self.selected = 0
        self.flash = 0.0

    def tick(self, dt, opened):
        active = opened or self.progress > 0
        if active:
            self.clock += dt
            self.flash = max(0, self.flash-dt)
        speed = 1 / (OPEN_SECONDS if opened else CLOSE_SECONDS)
        self.progress = max(0, min(1, self.progress + dt*speed*(1 if opened else -1)))
        return active

    @property
    def offset(self):
        return -round(SLIDE_PIXELS*(1-self.progress)**3)
