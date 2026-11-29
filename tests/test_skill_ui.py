import unittest
from unittest.mock import patch, MagicMock
from main import MapGame
from equipment_ui import skill_slots,hovered_skill,handle_clicks,draw_skill_slots
from skill_catalog import get_skill,state
from Ui.HUD.model import ASSETS
import combat_skill_settings as cfg


class SkillUITests(unittest.TestCase):
    def test_catalog_and_icons_for_both_slots_and_forms(self):
        for key in ('A','S'):
            info=get_skill('basic',key)
            self.assertTrue(ASSETS[info.icon].is_file())
            self.assertTrue(info.details())
            if key=='A':self.assertTrue(ASSETS[get_skill('giant',key).icon].is_file())
            else:self.assertIsNone(get_skill('giant',key))
        self.assertNotEqual(get_skill('basic','A').icon_index,get_skill('basic','S').icon_index)

    def test_settings_drive_description_and_actual_state(self):
        g=MapGame()
        info=get_skill('basic','S')
        with patch.object(cfg,'S_FULL_CHARGE_STUN',.7):
            self.assertTrue(any('0.7' in ko for ko,_ in info.details()))
        g.player.skills.start_s(g.player)
        self.assertEqual(state(g.player,info),(8,1,0))
        g.player.skills.charge=.6
        self.assertEqual(state(g.player,info),(8,1,1))

    def test_hover_tracks_animation_offset_and_click_does_not_cast(self):
        g=MapGame()
        g.gear.open=True
        g.gear.menu.progress=.4
        for key,(l,b,r,t) in skill_slots():
            g.inputs.mouse=((l+r)/2,(b+t)/2+g.gear.menu.offset)
            self.assertEqual(hovered_skill(g),key)
            g.inputs.clicks=[g.inputs.mouse]
            handle_clicks(g)
            self.assertFalse(g.player.skills.busy)
            self.assertEqual(g.player.skills.s_charges,2)
            self.assertEqual(g.player.skills.a_cooldown,0)
        g.gear.open=False
        self.assertIsNone(hovered_skill(g))

    def test_details_read_only_with_pending_equipment(self):
        g=MapGame()
        g.gear.equipment.slots[:]=['fang']*4
        drop=g.gear.add_drop('stone',g.player)
        g.gear.take(drop,g.player)
        g.gear.menu.progress=1
        g.inputs.mouse=(300,400)
        before=(g.gear.pending,g.gear.menu.selected,g.gear.equipment.slots.copy(),g.player.hp)
        hud=MagicMock()
        with patch('equipment_ui.frame'),patch('Ui.HUD.skill_icons.draw'):
            draw_skill_slots(hud,g)
        self.assertEqual(before,(g.gear.pending,g.gear.menu.selected,g.gear.equipment.slots,g.player.hp))
        self.assertTrue(any('혼불 폭쇄' in str(call) for call in hud.text.call_args_list))
        g.player.weapon='giant'
        hud.reset_mock()
        with patch('equipment_ui.frame'),patch('Ui.HUD.skill_icons.draw'):
            draw_skill_slots(hud,g)
        self.assertTrue(any('아직 구현되지' in str(call) for call in hud.text.call_args_list))


if __name__=='__main__':unittest.main()
