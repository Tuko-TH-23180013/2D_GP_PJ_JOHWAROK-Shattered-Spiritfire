import unittest
import sdl2
from main import MapGame
from life_visual import ATLAS,LifeVisual
from tests.test_shop_revive import finish_life,exit_shop


class LifeVisualTests(unittest.TestCase):
    def test_animation_locks_actions_and_only_revives_once(self):
        g=MapGame()
        g.enter_room(4)
        g.enter_room(6,weapon='giant')
        g.player.facing=-1
        g.player.hp=0
        g.update(.01)
        self.assertEqual((g.life.state,g.life.weapon),('dying','giant'))
        self.assertEqual(g.room_index,6)
        boss_x=g.boss.x
        g.inputs.held={sdl2.SDLK_RIGHT}
        g.inputs.pressed={sdl2.SDLK_f,sdl2.SDLK_x,sdl2.SDLK_TAB,sdl2.SDLK_LSHIFT}
        for _ in range(30):g.update(1/60)
        self.assertEqual(g.room_index,6)
        self.assertEqual(g.boss.x,boss_x)
        self.assertIsNone(g.player.attack)
        self.assertFalse(g.gear.open)
        for _ in range(35):g.update(1/60)
        self.assertEqual(g.room_index,4)
        self.assertEqual(g.life.state,'reviving')
        self.assertEqual(g.player.facing,-1)
        self.assertFalse(g.revive_available)
        finish_life(g)
        self.assertFalse(g.inputs.pressed or g.inputs.held)
        exit_shop(g)
        g.player.hp=0
        g.update(.01)
        finish_life(g)
        self.assertEqual(g.life.state,'dead')
        self.assertEqual(g.life.frame,4)
        self.assertTrue(g.run_dead)

    def test_air_death_rests_on_platform_at_all_frame_rates(self):
        for fps in (20,60,144):
            g=MapGame()
            g.enter_room(7)
            g.player.x,g.player.y=100,850
            g.player.hp=0
            g.update(1/fps)
            for _ in range(fps*3):g.update(1/fps)
            self.assertEqual(g.life.state,'dead')
            self.assertEqual(g.life.frame,4)
            self.assertTrue(any(abs(g.life.y-s.top)<1e-6 and
                                g.life.x<s.right and g.life.x+g.life.width>s.left
                                for s in g.world.solids))

    def test_restart_clears_animation_in_both_phases(self):
        for reviving in (False,True):
            g=MapGame()
            g.enter_room(4)
            g.enter_room(6)
            g.player.hp=0
            g.update(.01)
            if reviving:
                for _ in range(65):g.update(1/60)
                self.assertEqual(g.life.state,'reviving')
            g.inputs.pressed={sdl2.SDLK_r}
            g.update(.01)
            self.assertIsNone(g.life)
            self.assertEqual(g.room_index,0)
            self.assertFalse(g.revive_available)

    def test_final_death_requires_new_key_then_returns_home(self):
        from gamtu import HOME
        for key in (sdl2.SDLK_ESCAPE,sdl2.SDLK_r,sdl2.SDLK_x):
            g=MapGame()
            g.rewards.gold,g.rewards.jade=12,7
            g.player.hp=0
            g.inputs.pressed={sdl2.SDLK_r}
            g.update(.01)
            self.assertEqual(g.life.state,'dying')
            finish_life(g)
            g.inputs.held={key}
            g.inputs.clicks=[(640,324)]
            g.update(.1)
            self.assertEqual(g.life.state,'dead')
            g.inputs.pressed={key}
            g.update(.01)
            self.assertEqual((g.room_index,g.life.state),(HOME,'reviving'))
            self.assertFalse(g.inputs.pressed or g.pause.state)
            self.assertEqual((g.rewards.gold,g.rewards.jade),(0,7))

    def test_final_record_keeps_elapsed_and_duplicate_relics(self):
        g=MapGame()
        g.update(.05)
        before=g.play_seconds
        g.gear.open=True
        g.update(.1)
        self.assertEqual(g.play_seconds,before)
        g.enter_room(2)
        self.assertEqual(g.play_seconds,before)
        for i in range(4):
            g.gear.equipment.equip(i,'seed')
        g.player.hp=0
        g.update(.01)
        finish_life(g)
        self.assertEqual(g.life.items,('seed',)*4)
        self.assertEqual(g.life.inscriptions,(('생명',4),))
        self.assertEqual(g.play_seconds,before)
        self.assertFalse(any(g.gear.equipment.slots))
        g.inputs.pressed={sdl2.SDLK_f}
        g.update(.01)
        self.assertEqual(g.play_seconds,0)

    def test_frames_are_contained_and_final_pose_is_club_cell(self):
        for weapon in ('basic','giant'):
            sheet=ATLAS[weapon+'_life']
            self.assertEqual(len(sheet['frames']),9)
            for f in sheet['frames']:
                x,y,w,h=f['cell']
                cx,cy,cw,ch=f['content']
                self.assertGreater(cw*ch,0)
                self.assertGreaterEqual(cx,x)
                self.assertGreaterEqual(cy,y)
                self.assertLessEqual(cx+cw,x+w)
                self.assertLessEqual(cy+ch,y+h)
            self.assertEqual(LifeVisual('dead',weapon,1,0,0).frame,4)
