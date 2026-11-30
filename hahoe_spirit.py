"""혼기 축적과 저지 실패 검무. 피해는 공통 CombatSystem만 계산한다."""
from attack import Attack
from world import Rect
import random
from dataclasses import replace
from types import SimpleNamespace
import hahoe_settings as cfg


class SpiritCut(Attack):
    def __init__(self, owner, world, player, index, rng=None, *, opening_x=None, sector=None):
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
        if sector is not None:
            slot,total=sector
            span=(high-low)/total
            offset=rng.uniform(.05,.45) if slot==0 else rng.uniform(.55,.95) if slot==total-1 else rng.uniform(.08,.92)
            candidate=low+span*(slot+offset)
        elif opening_x is not None:
            # 벽에서는 가능한 가장 가까운 중심을 기준으로 두 검흔을 방 안에 분산한다.
            anchor=max(low,min(high,opening_x))
            radius=cfg.SPIRIT_OPENING_RADIUS
            candidate=rng.uniform(max(low,anchor-radius),min(high,anchor+radius))
        else:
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
        self.health_burst_used=False
        self.eruption_left=0.

    def begin(self,boss):
        self.mode='CHARGE';self.remaining=cfg.SPIRIT_CHARGE;self.age=0
        boss.pattern='SPIRIT';boss.state='CHARGE';boss.attack=None;boss.combo_index=None
        # 기존 누적 강인도는 보존. 축적 중 피해/강인도 공격 허용.
        boss.invulnerable=False

    def burst(self,boss,world,player):
        self.mode='BURST'
        self.index=0
        boss.pattern='SPIRIT'
        boss.combo_index=None
        boss.invulnerable=True
        boss.attack=SpiritWave(boss,world,player,0,self.rng)
        boss.state='STARTUP'

    def stop(self,boss):
        self.eruption_left=0.
        self.mode=None;self.remaining=0;self.cooldown=cfg.SPIRIT_INTERVAL
        boss.invulnerable=False

    def hit(self,boss,was_charging):
        if boss.state in ('DOWN','DEAD'):
            if was_charging and boss.state=='DOWN':boss.stagger_remaining=cfg.SPIRIT_DOWN
            self.stop(boss)

    def update(self,boss,dt,player,world):
        self.eruption_left=max(0.,self.eruption_left-dt)
        if not self.health_burst_used and boss.hp<=boss.max_hp*cfg.SPIRIT_HEALTH_THRESHOLD:
            self.health_burst_used=True
            self.eruption_left=cfg.SPIRIT_ERUPTION_SECONDS
            self.burst(boss,world,player)
            return True
        if self.mode is None:
            self.cooldown=max(0,self.cooldown-dt)
            return False
        self.age+=dt
        if self.mode=='CHARGE':
            self.remaining=max(0,self.remaining-dt)
            if self.remaining<=1e-9:
                self.burst(boss,world,player)
            return True
        boss.attack.update(dt);boss.state=boss.attack.phase
        if boss.state=='DONE':
            self.index+=1
            if self.index<len(cfg.SPIRIT_WAVES):
                boss.attack=SpiritWave(boss,world,player,self.index,self.rng);boss.state='STARTUP'
            else:
                self.stop(boss);boss.attack=None;boss.state='NORMAL'
                boss.cooldown=cfg.SPIRIT_REST;boss.draw_cooldown=cfg.DRAW_INTERVAL
        return True


class SpiritWave(Attack):
    """동시에 베는 검흔 묶음. 공유 명중 집합과 도달 가능한 지상 안전 위치 유지."""
    def __init__(self,owner,world,player,index,rng):
        count,startup,recovery=cfg.SPIRIT_WAVES[index]
        super().__init__(owner,replace(cfg.SPIRIT_RANDOM_HIT,startup=startup,recovery=recovery))
        self.index=index;self.cuts=[];self.hit_effects=[]
        self.x=player.x+player.width/2;self.width=0
        # 인지 여유0.12초 제외, 보수적 지상속도200. 벽 너머/발판 없는 위치는 후보 제외.
        distance=max(0,(startup-.12)*200)
        safe=[]
        for direction in (-1,1):
            for fraction in (0,.25,.5,.75,1):
                body=SimpleNamespace(x=player.x,y=player.y,width=player.width,height=player.height)
                world.move_x(body,direction*distance*fraction)
                floors=[s for s in world.solids if s.left<=body.x and s.right>=body.x+body.width and s.top<=body.y+.1]
                if not floors:continue
                floor=max(floors,key=lambda s:s.top)
                # 현재 평지 보스방 기준. 낭떠러지로 떨어져 피하는 후보는 채택하지 않는다.
                if abs(floor.top-player.y)>2:continue
                scale=getattr(player,'body_scale',1)
                half=player.width*scale/2;center=body.x+player.width/2
                safe.append(Rect(center-half,floor.top,center+half,floor.top+player.height*scale))
        # 공중일 때는 같은 x 아래 실제 지면을 기준으로 안전한 착지 공간을 남긴다.
        if not safe:
            floors=[s for s in world.solids if s.left<=player.x and s.right>=player.x+player.width and s.top<=player.y]
            if floors:
                floor=max(floors,key=lambda s:s.top)
                safe=[Rect(player.x,floor.top,player.x+player.width,floor.top+player.height*getattr(player,'body_scale',1))]
        sectors=list(range(count-1))
        rng.shuffle(sectors)
        for attempt in range(240):
            cut=SpiritCut(owner,world,player,index+attempt,rng,
                          opening_x=self.x if not self.cuts else None,
                          sector=(sectors[len(self.cuts)-1],count-1) if self.cuts else None)
            remaining=[b for b in safe if not cut.overlaps_target(b)]
            if safe and not remaining:continue
            if any(abs(cut.x-c.x)<35 for c in self.cuts):continue
            safe=remaining;cut.data=self.data;self.cuts.append(cut)
            if len(self.cuts)>=count:break
        self.safe_positions=tuple(safe)
        # 좁은 미래 지형에서 동시 수보다 안전 공간을 우선한다. 빈 묶음은 피해 없음.
        self.warning=Rect(min((c.bounds.left for c in self.cuts),default=self.x),
                          min((c.bounds.bottom for c in self.cuts),default=player.y),
                          max((c.bounds.right for c in self.cuts),default=self.x),
                          max((c.bounds.top for c in self.cuts),default=player.y))

    @property
    def bounds(self):return self.warning

    def overlaps_target(self,b):return any(c.overlaps_target(b) for c in self.cuts)

    def on_hit_target(self,target):
        self.hit_effects.append((target.x+target.width/2,target.y+target.height*.55,0))

    def update(self,dt):
        self.advance(dt)
        self.hit_effects=[(x,y,t+dt) for x,y,t in self.hit_effects if t+dt<.22]
        for cut in self.cuts:
            cut.data=self.data;cut.elapsed=self.elapsed
        return True
