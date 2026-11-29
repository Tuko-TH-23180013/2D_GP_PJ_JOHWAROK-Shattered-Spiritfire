import unittest
from unittest.mock import MagicMock, patch
from main import MapGame
from equipment_ui import buttons, hovered_loadout, draw_loadout_help
from skill_catalog import SKILLS


class LoadoutHelpTests(unittest.TestCase):
    def test_hover_is_read_only_and_follows_animation(self):
        g=MapGame();g.gear.open=True;g.gear.menu.progress=.4
        g.abilities.owned.update(('enlarge','blink'))
        before=(g.player.weapon,g.abilities.equipped,g.gear.menu.selected,g.gear.pending)
        found=[]
        for action,(l,b,r,t),_,_ in buttons(g):
            if not action.startswith(('form:','ability:')):continue
            g.inputs.mouse=((l+r)/2,(b+t)/2+g.gear.menu.offset)
            self.assertEqual(hovered_loadout(g),action)
            with patch('equipment_ui.frame'):
                draw_loadout_help(MagicMock(),g)
            found.append(action)
        self.assertEqual(len(found),4)
        self.assertEqual(before,(g.player.weapon,g.abilities.equipped,g.gear.menu.selected,g.gear.pending))
        g.inputs.mouse=(0,0);self.assertIsNone(hovered_loadout(g))
        g.gear.open=False;self.assertIsNone(hovered_loadout(g))

    def test_skill_descriptions_are_short_and_player_facing(self):
        for info in SKILLS.values():
            self.assertLessEqual(len(info.details()),6)
            for ko,en in info.details():
                for term in ('px','픽셀','판정','시험값','??'):
                    self.assertNotIn(term,ko+en)
