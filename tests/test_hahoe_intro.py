import unittest
import sdl2
from main import MapGame
from hahoe_intro import Introduction,READY_SECONDS


class IntroTests(unittest.TestCase):
    def game(self):
        g=MapGame();g.enter_room(6,hp=67,weapon='giant',play_intro=True)
        return g

    def test_frozen_simulation_and_ready_grace(self):
        g=self.game();initial=(g.player.x,g.player.y,g.boss.x,g.boss.draw_cooldown,g.boss.spirit.cooldown)
        g.inputs.held={sdl2.SDLK_RIGHT,sdl2.SDLK_x,sdl2.SDLK_a}
        g.inputs.pressed={sdl2.SDLK_TAB,sdl2.SDLK_SPACE,sdl2.SDLK_c}
        for _ in range(100):g.update(.1)
        self.assertEqual((g.player.x,g.player.y,g.boss.x,g.boss.draw_cooldown,g.boss.spirit.cooldown),initial)
        self.assertEqual((g.player.hp,g.player.weapon),(67,'giant'))
        self.assertFalse(g.gear.open or g.boss.attack or g.player.attack)
        g.update(.01);self.assertIsNotNone(g.intro)
        g.update(READY_SECONDS+.01)
        self.assertIsNone(g.intro);self.assertFalse(g.inputs.held or g.inputs.pressed)
        self.assertEqual(g.camera.zoom,g.stage.camera_zoom)

    def test_skip_requires_continuous_hold_and_pause_freezes_it(self):
        g=self.game();g.inputs.held={sdl2.SDLK_f};g.update(.6)
        g.inputs.held.clear();g.update(.1);self.assertEqual(g.intro.hold,0)
        g.inputs.held={sdl2.SDLK_f};g.update(.6)
        age=g.intro.age
        g.inputs.pressed={sdl2.SDLK_ESCAPE};g.update(.1)
        g.inputs.pressed.clear();g.update(2)
        self.assertEqual(g.intro.age,age)
        g.inputs.pressed={sdl2.SDLK_ESCAPE};g.update(.1);g.inputs.pressed.clear()
        g.update(.1);self.assertEqual(g.intro.hold,0)
        g.inputs.held={sdl2.SDLK_f};g.update(1.01)
        self.assertTrue(g.intro.finishing);self.assertIsNotNone(g.intro)
        g.update(READY_SECONDS+.01);self.assertIsNone(g.intro)

    def test_repeat_short_session_history_and_restart(self):
        g=self.game();g.inputs.held={sdl2.SDLK_f};g.update(1.01);g.update(1)
        g.restart();g.enter_room(6,play_intro=True)
        self.assertTrue(g.intro.short);self.assertEqual(g.intro.duration,2)
        g.update(2);g.update(1);self.assertIsNone(g.intro)
        self.assertFalse(MapGame().seen_intros)

    def test_door_triggers_and_no_intro_on_other_boss(self):
        g=MapGame();g.enter_room(5);g.gate_opening.opening=True;g.update(2)
        self.assertIsNotNone(g.intro);self.assertFalse(g.intro.short)
        g.enter_room(13,play_intro=True);self.assertIsNone(g.intro)

    def test_all_frames_and_camera_stays_inside_world(self):
        g=self.game();frames=set()
        for _ in range(1001):
            scene=g.intro
            frames.add(scene.frame);scene.camera(g)
            self.assertGreaterEqual(g.camera.x,0)
            self.assertLessEqual(g.camera.x+g.camera.visible_width,g.stage.width+.001)
            scene.update(.01)
        self.assertEqual(frames,set(range(36)))

    def test_restart_and_death_do_not_leave_modal_camera(self):
        g=self.game();g.update(3);g.inputs.pressed={sdl2.SDLK_r};g.update(.1)
        self.assertEqual(g.room_index,0);self.assertIsNone(g.intro)
        g=self.game();g.update(3);g.player.hp=0;g.update(.1)
        self.assertIsNotNone(g.life);self.assertIsNone(g.intro)

