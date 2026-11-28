"""Paused-world reward presentation; grants remain owned by RewardChest.claim."""
OPEN_SECONDS=.45
TAKE_SECONDS=.60

class RewardPresentation:
    def __init__(self):
        self.chest=None
        self.age=0
        self.take_age=None
        self.key=None
        self.target=(0,0)
        self.start=(640,465)
        self.message=('', '')

    @property
    def opening(self):
        return min(1,self.age/OPEN_SECONDS)

    @property
    def taking(self):
        return self.take_age is not None

    def tick(self,dt,chest):
        if self.taking:
            self.take_age+=dt
            if self.take_age>=TAKE_SECONDS:self.take_age=None
            return True
        if chest is not self.chest:
            self.chest=chest
            self.age=0
        if chest:self.age+=dt
        return False

    def take(self,chest,game,start):
        self.chest=chest
        self.key=chest.choices[chest.selected]
        self.start=start
        self.take_age=0
        if chest.kind=='ability':
            from Ui.HUD.play import SHIFT_CENTER
            self.target=SHIFT_CENTER
            self.message=('능력을 몸에 새겼습니다','Ability acquired')
        elif chest.received:
            self.target=game.camera.screen_point(game.player.x+game.player.width/2,game.player.y+45)
            self.message=('장비를 획득했습니다','Equipment acquired')
        else:
            drop=chest.delivered_drop
            self.target=game.camera.screen_point(drop.x+12,drop.y+12)
            self.message=('교체할 장비를 선택하세요' if game.gear.pending else '보상이 바닥에 놓였습니다',
                          'Choose equipment to replace' if game.gear.pending else 'Reward placed on ground')
