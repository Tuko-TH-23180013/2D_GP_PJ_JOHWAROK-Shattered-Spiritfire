import unittest
from unittest.mock import Mock,patch
from Ui.HUD.cooldown import fraction,sector,draw


class CooldownClockTests(unittest.TestCase):
    def test_sector_shrinks_clockwise_and_clamps(self):
        self.assertEqual(fraction(20,8),1)
        self.assertEqual(fraction(-1,8),0)
        self.assertEqual(fraction(1,0),0)
        def pixels(step):
            return {(x,y) for l,y,r,t in sector(22,step) for x in range(l,r)}
        self.assertLess(len(pixels(30)),len(pixels(60)))
        self.assertTrue(pixels(30)<=pixels(60)<=pixels(120))
        self.assertNotIn((10,0),pixels(60))
        self.assertIn((-10,0),pixels(60))
        self.assertIn((21,21),pixels(120))
        self.assertIn((-22,-22),pixels(120))
        self.assertEqual(len(pixels(120)),44*44)

    def test_ready_hidden_and_positive_time_never_zero(self):
        hud=Mock()
        with patch('Ui.HUD.cooldown.p2d.draw_rectangle'),patch('Ui.HUD.cooldown.p2d.draw_line'):
            draw(hud,0,0,48,0,8)
            hud.text.assert_not_called()
            draw(hud,0,0,48,.001,8)
            self.assertIn('0.1초',hud.text.call_args.args)

    def test_registry_uses_live_settings(self):
        from skill_catalog import get_skill
        with patch('combat_skill_settings.A_COOLDOWN',12):
            self.assertEqual(get_skill('basic','A').cooldown_seconds(),12)
        with patch('combat_skill_settings.S_RECHARGE',6):
            self.assertEqual(get_skill('basic','S').cooldown_seconds(),6)
