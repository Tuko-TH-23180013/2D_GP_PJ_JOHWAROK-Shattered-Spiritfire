import unittest
from monsters import Monster,SPECS
from attack import Attack
from normal_monster_visual import ATLAS,frame,geometry,source_rect,opacity


class NormalVisualTests(unittest.TestCase):
    def test_seven_complete_atlases(self):
        self.assertEqual(set(ATLAS),set(SPECS))
        for kind,sheet in ATLAS.items():
            self.assertEqual(len(sheet['frames']),9)
            for i in range(9):
                x,y,w,h = source_rect(kind,i)
                self.assertGreater(min(w,h),0)
                self.assertGreaterEqual(min(x,y),0)
                self.assertLessEqual(x+w,sheet['size'][0])
                self.assertLessEqual(y+h,sheet['size'][1])

    def test_attack_hurt_death_and_no_physics_mutation(self):
        for kind in SPECS:
            m = Monster(kind,500)
            before = vars(m).copy()
            geometry(m)
            self.assertEqual(before,vars(m))
            self.assertEqual(frame(m),0)
            m.attack = Attack(m,m.spec.attack)
            self.assertEqual(frame(m),2)
            m.attack.elapsed = m.attack.data.startup*.8
            self.assertEqual(frame(m),3)
            m.attack.elapsed = m.attack.data.startup+.01
            self.assertEqual(frame(m),4)
            m.hitstun_remaining = .5
            self.assertEqual(frame(m),6)
            m.hp = 0
            self.assertEqual(frame(m),7)
            m.death_age = 10
            self.assertEqual(frame(m),8)
            self.assertEqual(opacity(m),0)
