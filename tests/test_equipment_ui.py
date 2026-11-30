import unittest
import sdl2
from main import MapGame
from equipment_ui import buttons, handle_clicks, comparison


def click(game, action):
    rect=next(rect for name,rect,_,_ in buttons(game) if name==action)
    game.inputs.clicks=[((rect[0]+rect[2])/2,(rect[1]+rect[3])/2+game.gear.menu.offset)]
    handle_clicks(game)


class EquipmentUITests(unittest.TestCase):
    def test_open_close_pause_world_and_ability_timers(self):
        g=MapGame()
        g.abilities.cooldowns['blink']=3
        before=(g.elapsed,g.player.x,g.player.y,g.abilities.cooldowns.copy())
        g.inputs.pressed={sdl2.SDLK_TAB}
        g.update(.016)
        g.inputs.pressed=set()
        g.update(.3)
        self.assertEqual(g.gear.menu.progress,1)
        g.inputs.pressed={sdl2.SDLK_TAB}
        g.update(.016)
        self.assertFalse(g.gear.open)
        self.assertGreater(g.gear.menu.progress,0)
        g.inputs.pressed=set()
        g.update(.2)
        self.assertEqual(g.gear.menu.progress,0)
        self.assertEqual(before,(g.elapsed,g.player.x,g.player.y,g.abilities.cooldowns))
        g.update(.016)
        self.assertGreater(g.elapsed,before[0])

    def test_select_compare_and_confirm_once(self):
        g=MapGame()
        g.gear.equipment.slots[:]=['fang','fang','mirror','bell']
        g.player.refresh_stats()
        drop=g.gear.add_drop('stone',g.player)
        g.gear.take(drop,g.player)
        click(g,'slot:1')
        before=g.gear.equipment.slots.copy(),g.player.damage_multiplier
        delta,counts=comparison(g)
        self.assertAlmostEqual(delta['attack'],-.15)
        self.assertEqual(counts['맹공'],1)
        self.assertEqual(before,(g.gear.equipment.slots,g.player.damage_multiplier))
        click(g,'apply')
        click(g,'apply')
        self.assertTrue(drop.consumed)
        self.assertEqual(g.gear.equipment.slots[1],'stone')
        self.assertEqual(len(g.gear.drops),2)

    def test_reopen_during_close_and_reset(self):
        g=MapGame()
        g.gear.open=True
        g.update(.3)
        g.inputs.pressed={sdl2.SDLK_TAB}
        g.update(.03)
        middle=g.gear.menu.progress
        g.update(.03)
        self.assertTrue(g.gear.open)
        self.assertGreater(g.gear.menu.progress,middle)
        g.restart()
        self.assertFalse(g.gear.open)
        self.assertEqual(g.gear.menu.progress,0)

    def test_close_cancels_pending_and_blocks_clicks(self):
        g=MapGame()
        g.gear.equipment.slots[:]=['fang']*4
        drop=g.gear.add_drop('stone',g.player)
        g.gear.take(drop,g.player)
        g.gear.menu.tick(.1,True)
        click(g,'close')
        click(g,'apply')
        self.assertFalse(drop.consumed)
        self.assertIsNone(g.gear.pending)
        self.assertEqual(g.gear.equipment.slots,['fang']*4)

    def test_safe_form_and_ability_rules_preserved(self):
        g=MapGame()
        g.gear.open=True
        g.abilities.owned={'blink','enlarge'}
        g.abilities.equip('enlarge')
        click(g,'form:giant');click(g,'ability:blink')
        self.assertEqual(g.player.weapon,'basic')
        self.assertEqual(g.abilities.equipped,'enlarge')
        g.enter_room(4,hp=70)
        g.gear.open=True
        click(g,'form:giant')
        self.assertEqual(g.gear.editing_form,1)
        self.assertFalse(g.gear.select_form(g,'basic'))
        g.gear.select_form(g,'giant')
        click(g,'ability:blink')
        self.assertEqual(g.player.weapon,'basic')
        self.assertEqual(g.abilities.equipped,'blink')

    def test_death_discards_open_animation(self):
        g=MapGame()
        g.enter_room(4,hp=70)
        g.gear.open=True
        g.update(.3)
        g.player.hp=0
        g.update(.016)
        self.assertFalse(g.gear.open)
        self.assertEqual(g.gear.menu.progress,0)
