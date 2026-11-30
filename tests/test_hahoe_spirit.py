import unittest
import random
from attack import Attack,AttackData
from demo_bosses import Hahoe
from hahoe_spirit import SpiritCut,SpiritWave
from combat_system import CombatSystem
from player import Player
from world import World,Rect
import hahoe_settings as cfg


class SpiritTests(unittest.TestCase):
    def setUp(self):
        self.w=World([Rect(0,0,1800,100)])
        self.b=Hahoe(700);self.p=Player(650,100);self.p.facing=1
        self.c=CombatSystem(self.w)

    def hit(self,damage=1,stagger=50):
        a=Attack(self.p,AttackData('test',0,.2,0,damage,stagger,160,100))
        self.c.begin_frame();self.c.resolve([a],[self.b])

    def test_reserved_charge_waits_for_combo_and_recovery(self):
        self.b.spirit.cooldown=0;self.b.begin_cut(0)
        self.b.update(2,self.p,self.w);self.assertEqual(self.b.combo_index,1)
        self.b.update(2,self.p,self.w);self.assertIsNone(self.b.spirit.mode)
        self.b.update(.1,self.p,self.w);self.assertIsNone(self.b.spirit.mode)
        self.b.update(1,self.p,self.w);self.assertEqual(self.b.spirit.mode,'CHARGE')

    def test_keeps_stagger_and_hit_interrupts_with_long_down(self):
        self.b.stagger=40;self.b.spirit.begin(self.b)
        self.b.update(2,self.p,self.w);self.assertEqual(self.b.stagger,40)
        self.hit(stagger=self.b.stagger_limit-40);self.assertEqual(self.b.state,'DOWN')
        self.assertEqual(self.b.stagger_remaining,cfg.SPIRIT_DOWN)
        self.assertIsNone(self.b.spirit.mode);self.assertFalse(self.b.invulnerable)

    def test_recovery_protects_stagger_but_not_health(self):
        self.hit(stagger=cfg.STAGGER_LIMIT)
        self.c.update_target(self.b,self.b.stagger_remaining)
        self.b.update(.01,self.p,self.w)
        self.b.update(.7,self.p,self.w)
        hp=self.b.hp
        self.b.update(cfg.STAGGER_RESIST_SECONDS-.1,self.p,self.w)
        self.hit(stagger=cfg.STAGGER_LIMIT)
        self.assertEqual((self.b.hp,self.b.stagger),(hp-1,0))
        self.b.update(.11,self.p,self.w)
        self.assertEqual(self.b.stagger_limit,cfg.STAGGER_LIMIT+cfg.STAGGER_DOWN_GAIN)
        self.hit(stagger=self.b.stagger_limit)
        self.assertEqual(self.b.state,'DOWN')

    def test_health_burst_interrupts_charge_once(self):
        self.b.spirit.begin(self.b)
        self.b.hp=cfg.MAX_HP*cfg.SPIRIT_HEALTH_THRESHOLD
        self.b.update(.01,self.p,self.w)
        self.assertEqual(self.b.spirit.mode,'BURST')
        self.assertEqual(self.b.attack.phase,'STARTUP')
        self.assertGreater(self.b.spirit.eruption_left,0)
        self.b.spirit.stop(self.b)
        self.b.attack=None
        self.b.update(.01,self.p,self.w)
        self.assertIsNone(self.b.spirit.mode)

    def test_time_growth_counts_intervals_and_preserves_progress(self):
        self.b.stagger=17
        self.b.update(cfg.STAGGER_GROWTH_SECONDS*2,self.p,self.w)
        self.assertEqual(self.b.stagger_limit,cfg.STAGGER_LIMIT+2*cfg.STAGGER_TIME_GAIN)
        self.assertEqual(self.b.stagger,17)

    def test_failure_random_cuts_invulnerability_and_cleanup(self):
        self.b.spirit.begin(self.b);self.b.update(cfg.SPIRIT_CHARGE,self.p,self.w)
        before=self.b.hp;self.hit(100,90);self.assertEqual(self.b.hp,before)
        seen=[]
        for _ in range(cfg.SPIRIT_RANDOM_CUT_COUNT):
            seen.append(self.b.attack.index);self.b.update(3,self.p,self.w)
        self.assertEqual(seen,list(range(cfg.SPIRIT_RANDOM_CUT_COUNT)));self.assertFalse(self.b.invulnerable)
        self.assertIsNone(self.b.attack);self.assertEqual(self.b.spirit.cooldown,cfg.SPIRIT_INTERVAL)

    def test_random_locations_and_reachable_safe_space(self):
        centers=set()
        for seed in range(200):
            self.p.x=(10,650,1750)[seed%3]
            a=SpiritCut(self.b,self.w,self.p,seed%5,random.Random(seed))
            centers.add(round(a.x))
            self.assertNotEqual(a.polygon[0][0],a.polygon[3][0])
            self.assertGreaterEqual(a.bounds.left,0);self.assertLessEqual(a.bounds.right,1800)
            # 예고1초 내 지상 이동 200 이내에 몸 전체가 안전한 위치 존재.
            safe=[x for x in range(max(0,int(self.p.x)-200),min(1764,int(self.p.x)+200)+1,5)
                  if not a.overlaps_target(Rect(x,100,x+36,164))]
            self.assertTrue(safe,seed)
        self.assertGreater(len(centers),50)

    def test_target_locked_and_wall_blocks(self):
        a=SpiritCut(self.b,self.w,self.p,2);old=a.bounds
        self.p.x=1100;self.assertEqual(a.bounds,old)
        a.elapsed=a.data.startup;self.c.resolve([a],[self.p]);self.assertEqual(self.p.hp,100)
        self.w.solids.append(Rect(800,100,820,500));self.p.x=900
        for index in range(3):
            a=SpiritCut(self.b,self.w,self.p,index);self.assertGreaterEqual(a.bounds.left,820)

    def test_diagonal_empty_corners_do_not_damage(self):
        for seed in range(20):
            a=SpiritCut(self.b,self.w,self.p,0,random.Random(seed))
            if a.bounds.right-a.bounds.left>100:break
        b=a.bounds
        corners=[Rect(b.left, b.bottom,b.left+2,b.bottom+2),Rect(b.right-2,b.bottom,b.right,b.bottom+2)]
        self.assertTrue(any(not a.overlaps_target(c) for c in corners))

    def test_boss_position_does_not_anchor_random_cut(self):
        a=SpiritCut(self.b,self.w,self.p,1,random.Random(5))
        self.b.x=1400
        b=SpiritCut(self.b,self.w,self.p,1,random.Random(5))
        self.assertEqual(a.polygon,b.polygon)

    def test_lethal_charge_and_player_death_clear_mode(self):
        self.b.spirit.begin(self.b);self.hit(cfg.MAX_HP,90)
        self.assertEqual(self.b.state,'DEAD');self.assertIsNone(self.b.spirit.mode)
        self.b=Hahoe(700);self.b.spirit.begin(self.b);self.b.update(5,self.p,self.w)
        self.p.hp=0;self.b.update(.01,self.p,self.w)
        self.assertFalse(self.b.invulnerable);self.assertIsNone(self.b.attack)

    def test_new_encounter_resets_everything(self):
        self.b.spirit.begin(self.b);other=Hahoe()
        self.assertIsNone(other.spirit.mode);self.assertEqual(other.spirit.cooldown,25)

    def test_each_cut_only_hits_once(self):
        a=SpiritCut(self.b,self.w,self.p,0,random.Random(4));a.elapsed=a.data.startup
        self.p.x=(a.polygon[0][0]+a.polygon[1][0])/2-18
        for _ in range(3):
            self.p.hurt_invulnerability=0;self.c.begin_frame();self.c.resolve([a],[self.p])
        self.assertEqual(self.p.hp,78);self.assertEqual(len(a.hit_effects),1)

    def test_waves_accelerate_and_keep_shared_safe_position(self):
        for seed in range(40):
            self.p.x=(10,650,1750)[seed%3]
            previous=2
            for i,(count,startup,recovery) in enumerate(cfg.SPIRIT_WAVES):
                wave=SpiritWave(self.b,self.w,self.p,i,random.Random(seed))
                self.assertEqual(len(wave.cuts),count,(seed,i))
                if i==0 and self.p.x==650:
                    self.assertLessEqual(abs(wave.cuts[0].x-wave.x),cfg.SPIRIT_OPENING_RADIUS)
                xs=[cut.x for cut in wave.cuts]
                self.assertGreater(max(xs)-min(xs),800)
                self.assertLess(wave.data.startup,previous);previous=wave.data.startup
                self.assertTrue(wave.safe_positions)
                for safe in wave.safe_positions:self.assertFalse(wave.overlaps_target(safe))

    def test_simultaneous_intersections_damage_once_per_wave(self):
        wave=SpiritWave(self.b,self.w,self.p,4,random.Random(7))
        first=wave.cuts[0];wave.cuts=[first,first,first]
        self.p.x=(first.polygon[0][0]+first.polygon[1][0])/2-18
        wave.update(wave.data.startup)
        for _ in range(3):
            self.p.hurt_invulnerability=0;self.c.begin_frame();self.c.resolve([wave],[self.p])
        self.assertEqual(self.p.hp,78)
        self.assertEqual(len(wave.hit_effects),1)
