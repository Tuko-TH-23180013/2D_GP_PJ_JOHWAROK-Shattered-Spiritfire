"""혼기 축적과 저지 실패 검무. 피해는 공통 CombatSystem만 계산한다."""
from attack import Attack
from world import Rect
import random
import hahoe_settings as cfg


class SpiritCut(Attack):
    def __init__(self, owner, world, player, index, rng=None):
        super().__init__(owner, cfg.SPIRIT_RANDOM_HIT)
        rng=rng or random
        self.index=index
        # 플레이어 아래 연결된 지면의 좌우 구간. 보스 위치/바라보는 방향에 종속되지 않는다.
        floors=[s for s in world.solids if not s.one_way and s.top<=player.y+.1
                and s.left<=player.x+player.width/2<=s.right]
        floor=max(floors,key=lambda s:s.top) if floors else Rect(owner.x-600,owner.y-100,owner.x+600,owner.y)
        left,right=floor.left,floor.right;bottom=floor.top
        for s in world.solids:
            if s.one_way or s.top<=bottom or s.bottom>=bottom+player.height:continue
            if s.right<=player.x:left=max(left,s.right)
            elif s.left>=player.x+player.width:right=min(right,s.left)
        width=max(1,right-left)
        half=min(cfg.SPIRIT_RANDOM_HALF_WIDTH,width*.08)
        tilt=rng.choice((-1,1))*min(cfg.SPIRIT_RANDOM_TILT,width*.35)
        margin=half+abs(tilt)/2+4
        low,high=left+margin,right-margin
        # 근처와 맵 전체 후보를 번갈아 사용. 예고 시작 후 위치는 절대 추적하지 않는다.
        candidate=player.x+player.width/2+rng.uniform(-60,60) if index%2==0 else rng.uniform(low,high)
        center=max(low,min(high,candidate))
        height=cfg.SPIRIT_RANDOM_HEIGHT
        self.polygon=((center-tilt/2-half,bottom),(center-tilt/2+half,bottom),
                      (center+tilt/2+half,bottom+height),(center+tilt/2-half,bottom+height))
        self.warning=Rect(min(x for x,y in self.polygon),bottom,max(x for x,y in self.polygon),bottom+height)
        # 맵에서 발생하는 검흔의 충돌 원점. 보스와의 사이에 벽이 있다는 이유로 무효화하지 않는다.
        self.x=center;self.width=0
        self.hit_effects=[]

    @property
    def bounds(self):return self.warning

    def overlaps_target(self,b):
        rect=((b.left,b.bottom),(b.right,b.bottom),(b.right,b.top),(b.left,b.top))
        axes=[(1,0),(0,1)]
        for i,p in enumerate(self.polygon):
            q=self.polygon[(i+1)%4];axes.append((-(q[1]-p[1]),q[0]-p[0]))
        for nx,ny in axes:
            a=[x*nx+y*ny for x,y in self.polygon];c=[x*nx+y*ny for x,y in rect]
            if max(a)<=min(c) or max(c)<=min(a):return False
        return True

    def on_hit_target(self,target):
        self.hit_effects.append((target.x+target.width/2,target.y+target.height*.55,0))

    def update(self,dt):
        self.hit_effects=[(x,y,t+dt) for x,y,t in self.hit_effects if t+dt<.22]
        self.advance(dt)


class SpiritCycle:
    def __init__(self):
        self.cooldown=cfg.SPIRIT_FIRST_DELAY
        self.mode=None
        self.remaining=0
        self.age=0
        self.index=0
        self.rng=random.Random()

    def begin(self,boss):
        self.mode='CHARGE';self.remaining=cfg.SPIRIT_CHARGE;self.age=0
        boss.pattern='SPIRIT';boss.state='CHARGE';boss.attack=None;boss.combo_index=None
        # 기존 누적 강인도는 보존. 축적 중 피해/강인도 공격 허용.
        boss.invulnerable=False

    def stop(self,boss):
        self.mode=None;self.remaining=0;self.cooldown=cfg.SPIRIT_INTERVAL
        boss.invulnerable=False

    def hit(self,boss,was_charging):
        if boss.state in ('DOWN','DEAD'):
            if was_charging and boss.state=='DOWN':boss.stagger_remaining=cfg.SPIRIT_DOWN
            self.stop(boss)

    def update(self,boss,dt,player,world):
        if self.mode is None:
            self.cooldown=max(0,self.cooldown-dt)
            return False
        self.age+=dt
        if self.mode=='CHARGE':
            self.remaining=max(0,self.remaining-dt)
            if self.remaining<=1e-9:
                self.mode='BURST';self.index=0;boss.invulnerable=True
                boss.attack=SpiritCut(boss,world,player,0,self.rng);boss.state='STARTUP'
            return True
        boss.attack.update(dt);boss.state=boss.attack.phase
        if boss.state=='DONE':
            self.index+=1
            if self.index<cfg.SPIRIT_RANDOM_CUT_COUNT:
                boss.attack=SpiritCut(boss,world,player,self.index,self.rng);boss.state='STARTUP'
            else:
                self.stop(boss);boss.attack=None;boss.state='NORMAL'
                boss.cooldown=cfg.SPIRIT_REST;boss.draw_cooldown=cfg.DRAW_INTERVAL
        return True
