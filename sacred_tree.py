"""Sacred tree encounter. All distances are world units, timers are trial seconds."""
from math import sin, pi
from random import choice
from attack import Attack, AttackData
from world import Rect
from combat_system import overlaps
from demo_bosses import Guardian

ENTRANCE_SECONDS = 4.8
REVEAL_TIME = 2.35
FUSION_IMPACT = 1.55
FUSION_SECONDS = 3.4
FUSED_DAMAGE_REDUCTION = .30
TREE_STAGGER_BASE = 720
TREE_STAGGER_PERIOD = 20.0
TREE_STAGGER_TIME_GAIN = 45
TREE_STAGGER_DOWN_GAIN = 240
TREE_STAGGER_GUARD = 8.0
DEPARTURE_SECONDS = 4.2

MOVES = { # windup, active, recovery, damage
    'SWING': (.80,.20,.85,19), 'STEP': (.85,.58,.75,21),
    'BITE': (.85,.30,.85,23), 'GRASP': (1.05,.35,1.1,31),
    'ROOTS': (1.45,.42,.55,27), 'QUAKE': (.85,1.15,.30,25),
    'ROOT_TAP': (.92,.18,.65,15),
    'SHADOW': (1.5,.45,1.15,32),
}
AREA_MOVES = ("ROOTS","QUAKE","SHADOW")
FUSED_DAMAGE_SCALE = 1.2
FIRST_AREA, AREA_INTERVAL, FIRST_BIND, BIND_INTERVAL = 30.,35.,18.,26.


BIND_SECONDS = 3.5
LEAD_SECONDS = .22
MAX_LEAD = 64


class TreeStrike(Attack):
    sled_radius = 57
    sled_height = 43
    sled_outer = 475
    sled_inner = 115

    def __init__(self, boss, target, move, beat=0):
        wind,active,rest,damage=MOVES[move]
        self.fused=boss.phase_number==2
        if self.fused:
            damage=round(damage*FUSED_DAMAGE_SCALE)
            self.sled_radius,self.sled_height=68,50
            if move=='QUAKE':
                active*=.84
        self.shelter_half=74 if self.fused else 90
        self.palm_radius=82 if self.fused else 67
        if move=='QUAKE' and beat==2:
            wind+=.42
        super().__init__(boss, AttackData(move,wind,active,rest,damage,0,0,0))
        self.move,self.beat=move,beat
        self.center=boss.x+boss.width/2
        self.target=target
        self.hand_shift=max(-90,min(90,target-(self.center+self.facing*270)))
        self.arena=boss.arena
        self.floor=boss.y
        # Adjacent clear lanes allow the second eruption to be reached on foot.
        if move=='SHADOW':
            # Inside the planted wrist on the player's side, fixed at windup.
            self.safe=self.center+self.facing*(270-65)
        else:
            self.safe=max(110,min(self.arena-110,self.target+(115 if self.target<self.arena/2 else -115)))

    def wrist_offset(self):
        """Offset from the resting wrist; damage and riding share this trajectory."""
        wind = min(1., self.elapsed / self.data.startup)
        rest = max(0., (self.elapsed-self.data.startup-self.data.active)/self.data.recovery)
        if wind < .72:
            return self.hand_shift*wind/.72, 80 * sin(wind/.72*pi/2)
        if wind < 1:
            return self.hand_shift, 80 - 140*((wind-.72)/.28)**2
        return self.hand_shift*(1-min(1.,rest)), -60 * (1-min(1.,max(0.,(rest-.35)/.65)))

    @property
    def sled_x(self):
        t=max(0.,min(1.,(self.elapsed-self.data.startup)/self.data.active))
        start,end=self.sled_path
        return start+(end-start)*t*t*(3-2*t)

    @property
    def sled_path(self):
        shift=max(-140,min(48,abs(self.target-self.center)-315))
        start=self.center+self.facing*(self.sled_outer+shift)
        start=max(self.sled_radius,min(self.arena-self.sled_radius,start))
        return start,start-self.facing*(self.sled_outer-self.sled_inner)

    def wrist_x(self):
        dx,_=self.wrist_offset()
        return self.center+self.facing*270+dx

    @property
    def warning_zones(self):
        if self.move == 'QUAKE':
            return [Rect(0,self.floor,self.arena,self.floor+32)]
        if self.move == 'SWING':
            x=self.center+self.facing*270+self.hand_shift
            return [Rect(max(0,x-self.palm_radius),self.floor,min(self.arena,x+self.palm_radius),self.floor+23)]
        if self.move == 'STEP':
            start,end=self.sled_path
            return [Rect(max(0,min(start,end)-self.sled_radius),self.floor,
                         min(self.arena,max(start,end)+self.sled_radius),self.floor+self.sled_height)]
        return self.zones

    @property
    def zones(self):
        c,t,w=self.center,self.target,self.arena
        progress=max(0,min(1,(self.elapsed-self.data.startup)/self.data.active))
        if self.move=='ROOTS':
            spans=[(0,self.safe-102),(self.safe+102,w)];height=270
        elif self.move=='QUAKE':
            radius=progress*w
            spans=[(c-radius-28,c-radius+28),(c+radius-28,c+radius+28)];height=32
        elif self.move=='SHADOW':
            # The planted wrist is the shelter, within running distance at the cue.
            spans=[(0,self.safe-self.shelter_half),(self.safe+self.shelter_half,w)];height=145
        elif self.move=='ROOT_TAP':
            radius=66 if self.fused else 52
            spans=[(t-radius,t+radius)];height=78
        elif self.move=='STEP':
            spans=[(self.sled_x-self.sled_radius,self.sled_x+self.sled_radius)];height=self.sled_height
        elif self.move=='SWING':
            hand=self.wrist_x()
            spans=[(hand-self.palm_radius,hand+self.palm_radius)]
            height=23  # The upper bark is the rideable surface, dangerous underneath.
        elif self.move=='GRASP':
            radius=205 if self.fused else 165
            spans=[(t-radius,t+radius)];height=168 if self.fused else 130
        else:
            hand=max(c-255,min(c+255,t))
            radius=146 if self.fused else 122
            spans=[(hand-radius,hand+radius)];height=112
        return [Rect(max(0,l),self.floor,min(w,r),self.floor+height) for l,r in spans if r>0 and l<w]

    @property
    def bounds(self):
        return Rect(0,self.floor,self.arena,self.floor+300)

    def overlaps_target(self,target):
        return any(overlaps(z,target) for z in self.zones)


class SacredTree(Guardian):
    width,height=450,350
    center_travel=64

    def __init__(self,x,arena):
        super().__init__(x)
        self.arena=arena
        self.hp=self.max_hp=2300
        self.stagger_limit=TREE_STAGGER_BASE
        self.combat_seconds=0.
        self.down_count=0
        self.stagger_resist_remaining=0.
        self.phase_number=1
        self.scene=None
        self.scene_time=0.
        self.area_timer,self.bind_timer=FIRST_AREA,FIRST_BIND
        self.binding=0.
        self.last_area=None
        self.basic_due=False
        self.age=0.
        self.last_player_x=None
        self.player_speed=0.
        self.binding_broken=0.

    def preview_stride(self,distance):
        home=(self.arena-self.width)/2
        destination=max(home-self.center_travel,min(home+self.center_travel,self.x+distance))
        return destination-self.x

    def stride(self,world,distance):
        world.move_x(self,self.preview_stride(distance))

    def start_scene(self,scene):
        self.scene,self.scene_time=scene,0.
        self.attack=None
        self.binding=0
        self.invulnerable=True
        self.state='NORMAL'
        self.projectiles.clear()

    @property
    def damage_reduction(self):
        return FUSED_DAMAGE_REDUCTION if self.phase_number==2 else 0.

    @property
    def can_accumulate_stagger(self):
        return super().can_accumulate_stagger and not self.scene and self.stagger_resist_remaining<=0.

    def on_combat_hit(self):
        if self.hp<=0 and self.phase_number==1:
            self.phase_number=2
            # Keep this actor alive while its second health bar fills.
            self.hp=1
            self.start_scene('fusion')
            self.last_area=None
            self.area_timer=6.
            self.stagger=self.stagger_remaining=0
            return
        previous_state=self.state
        super().on_combat_hit()
        if self.state=='DOWN' and previous_state!='DOWN':
            self.down_count+=1
            self.stagger_limit+=TREE_STAGGER_DOWN_GAIN
            if self.binding:
                self.binding_broken=.6
            self.binding=0
            self.basic_due=True

    def begin(self,player,move,beat=0):
        lead=max(-MAX_LEAD,min(MAX_LEAD,self.player_speed*LEAD_SECONDS))
        target=max(0,min(self.arena,player.x+player.width/2+lead))
        self.facing=1 if target>=self.x+self.width/2 else -1
        self.pattern=move
        self.attack=TreeStrike(self,target,move,beat)
        self.state='STARTUP'

    def update(self,dt,player,world):
        if self.hp<=0:
            self.spirit_target=(min(self.arena-95,player.x+player.width/2+45),player.y+player.height+18)
        self.age+=dt
        if dt>0 and self.last_player_x is not None:
            self.player_speed=(player.x-self.last_player_x)/dt
        self.last_player_x=player.x
        self.binding_broken=max(0,self.binding_broken-dt)
        if not self.scene and self.hp>0 and player.hp>0:
            self.combat_seconds+=dt
            intervals=int((self.combat_seconds+1e-9)/TREE_STAGGER_PERIOD)
            self.stagger_limit=(TREE_STAGGER_BASE+intervals*TREE_STAGGER_TIME_GAIN
                                +self.down_count*TREE_STAGGER_DOWN_GAIN)
            self.stagger_resist_remaining=max(0.,self.stagger_resist_remaining-dt)
        waking=self.state=='WAKE'
        if not self.begin_update(dt,player,world):
            if waking and self.state=='NORMAL':
                self.stagger_resist_remaining=TREE_STAGGER_GUARD
            return
        if self.scene:
            self.scene_time+=dt
            if self.scene=='fusion':
                fill=min(1.,max(0.,(self.scene_time-.20)/(FUSION_SECONDS-.55)))
                self.hp=max(1,round(self.max_hp*fill*fill*(3-2*fill)))
            if self.scene_time >= (FUSION_SECONDS if self.scene=='fusion' else ENTRANCE_SECONDS):
                self.scene=None
                self.invulnerable=False
                self.cooldown=.7
            return
        self.area_timer-=dt
        self.bind_timer-=dt
        if self.binding>0:
            self.binding=max(0,self.binding-dt)
            if not self.binding:self.begin(player,'GRASP')
            return
        a=self.attack
        if a:
            a.advance(dt)
            self.state=a.phase
            if a.phase=='ACTIVE' and a.move=='QUAKE':
                self.stride(world,self.facing*155*dt)
            if a.phase=='DONE':
                if a.move=='QUAKE' and a.beat<2:
                    self.begin(player,'QUAKE',a.beat+1)
                elif a.move=='ROOTS' and self.phase_number==2 and not a.beat:
                    self.begin(player,'ROOTS',1)
                    self.attack.safe=a.safe+(210 if a.safe<self.arena/2 else -210)
                else:
                    self.attack=None
                    self.state='NORMAL'
                    self.cooldown=.55
            return
        self.cooldown=max(0,self.cooldown-dt)
        if self.cooldown:return
        if not self.basic_due and self.area_timer<=0:
            if self.last_area:
                move=choice([m for m in AREA_MOVES if m!=self.last_area])
            else:
                move='SHADOW' if self.phase_number==2 else 'ROOTS'
            self.last_area=move
            self.area_timer=AREA_INTERVAL
            self.basic_due=True
            self.begin(player,move)
        elif not self.basic_due and self.bind_timer<=0:
            self.binding=BIND_SECONDS
            self.bind_timer=BIND_INTERVAL
            self.basic_due=True
        else:
            dx=player.x+player.width/2-self.x-self.width/2
            if abs(dx)>self.width*.5+55:
                self.facing=1 if dx>0 else -1
                old_x=self.x
                self.stride(world,self.facing*150*dt)
                if abs(self.x-old_x)>.001:
                    return
                self.begin(player,'ROOT_TAP')
                self.basic_due=False
                return
            moves=('SWING','STEP','BITE') if self.phase_number==2 else ('SWING','STEP')
            self.begin(player,moves[self.pattern_index%len(moves)])
            self.pattern_index+=1
            self.basic_due=False

    @property
    def hurt_regions(self):
        regions=[self.bounds]
        a=self.attack
        if a and a.move=='SWING' and a.phase=='RECOVERY':
            x=a.wrist_x()
            _,dy=a.wrist_offset()
            regions.append(Rect(x-67,self.y,x+67,self.y+83+dy))
        return regions

    @property
    def death_done(self):
        return self.hp<=0 and self.death_age>=DEPARTURE_SECONDS

    def sync_limbs(self,world,player):
        """Replace only this actor's moving supports, preserving rider and drop-through."""
        previous=getattr(self,'limbs',())
        center=self.x+self.width/2
        limbs=[]
        if self.hp>0:
            for side in (-1,1):
                lift=0.
                if self.scene=='entrance':
                    # The wrist nearest the gate answers first, then the far wrist.
                    t = max(0, min(1, (self.scene_time-REVEAL_TIME-(0 if side<0 else .36))/1.45))
                    lift = 62*sin(pi*t)**2
                if self.scene=='fusion':
                    t=max(0,min(1,(self.scene_time-.6)/2.45))
                    lift=side*41*sin(pi*t)**2 + 18*sin(4*pi*t)*sin(pi*t)
                if self.attack and self.attack.move!='STEP' and self.attack.facing==side:
                    a=self.attack
                    lift=sin(pi*min(1,a.elapsed/a.data.startup))*42 if a.phase=='STARTUP' else 0.
                for spread,level,half in ((270,83,67),(165,174,62)):
                    x=center+side*(spread+lift*.14)
                    y=self.y+level+lift*(1 if spread>200 else .4)
                    if spread==270 and self.attack and self.attack.facing==side and self.attack.move=='SWING':
                        dx,dy=self.attack.wrist_offset()
                        x=center+side*spread+dx
                        y=self.y+level+dy
                    limbs.append(Rect(x-half,y-9,x+half,y,True))
        for index,old in enumerate(previous):
            world.solids.remove(old)
            if index>=len(limbs):continue
            new=limbs[index]
            if old in player.drop_platforms:
                player.drop_platforms.discard(old)
                player.drop_platforms.add(new)
            elif player.grounded and abs(player.y-old.top)<.001 and player.x<old.right and player.x+player.width>old.left:
                world.move_x(player,new.left-old.left)
                player.y=new.top
        world.solids.extend(limbs)
        self.limbs=limbs
