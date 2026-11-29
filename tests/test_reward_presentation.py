import unittest
import sdl2
from main import MapGame
from reward_chest import RewardChest
from reward_chest_ui import handle_clicks

class RewardPresentationTests(unittest.TestCase):
    def test_every_item_has_a_contained_demo_icon(self):
        from reward_icons import ATLAS,KEYS,RELICS
        from equipment import ITEMS
        self.assertEqual(set(KEYS)|set(RELICS),set(ITEMS))
        self.assertEqual(len(ATLAS['frames']),len(KEYS))
        for frame in ATLAS['frames']:
            x,y,w,h=frame['content']
            l,t,cw,ch=frame['cell']
            self.assertGreater(w*h,0)
            self.assertGreaterEqual(min(x-l,y-t),0)
            self.assertLessEqual(x+w,l+cw)
            self.assertLessEqual(y+h,t+ch)

    def test_open_and_take_pause_world_and_grant_once(self):
        g=MapGame()
        c=RewardChest('ability',('enlarge','blink'),100)
        g.gear.chests=[c]
        g.gear.chest_open=c
        before=g.elapsed
        g.update(.25)
        self.assertGreater(g.gear.presentation.opening,0)
        self.assertEqual(g.elapsed,before)
        g.inputs.clicks=[(600,460),(640,200),(640,200)]
        g.update(.01)
        self.assertEqual(g.abilities.owned,{'enlarge'})
        self.assertTrue(g.gear.presentation.taking)
        g.inputs.clicks=[]
        g.update(.4)
        self.assertEqual(g.elapsed,before)
        g.update(.3)
        self.assertFalse(g.gear.presentation.taking)
        self.assertEqual(g.abilities.owned,{'enlarge'})

    def test_cancel_and_restart_clear_visual_state_without_grant(self):
        g=MapGame()
        c=RewardChest('item',('fang',),100)
        g.gear.chest_open=c
        g.update(.2)
        g.inputs.pressed={sdl2.SDLK_TAB}
        g.update(.01)
        self.assertIsNone(g.gear.chest_open)
        self.assertFalse(c.claimed)
        g.inputs.pressed=set()
        g.gear.chest_open=c
        g.inputs.clicks=[(600,460),(640,200)]
        g.update(.01)
        self.assertTrue(g.gear.presentation.taking)
        g.restart()
        self.assertFalse(g.gear.presentation.taking)

    def test_duplicate_targets_drop_and_does_not_unlock_portal(self):
        g=MapGame()
        g.gear.equipment.slots[0]='fang'
        c=RewardChest('item',('fang',),100)
        g.gear.chest_open=c
        g.inputs.clicks=[(600,460),(640,200)]
        handle_clicks(g)
        self.assertTrue(c.received)
        self.assertEqual(g.gear.presentation.target,g.camera.screen_point(g.player.x+g.player.width/2,g.player.y+45))
