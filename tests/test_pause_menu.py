import unittest
import sdl2
from main import MapGame,InputState
from cursor_visibility import menu_needs_cursor


def press(g,key):
    g.inputs.pressed={key};g.inputs.clicks=[];g.update(.1)


def click(g,name):
    rect=next(r for n,r,*_ in g.pause.buttons() if n==name)
    g.inputs.pressed=set();g.inputs.clicks=[((rect[0]+rect[2])/2,(rect[1]+rect[3])/2)]
    g.update(.1)


class PauseTests(unittest.TestCase):
    def test_pauses_everything_and_blocks_restart(self):
        g=MapGame();g.gear.open=True;g.abilities.cooldowns['blink']=3
        before=(g.elapsed,g.player.x,g.gear.menu.clock,g.abilities.cooldowns.copy())
        press(g,sdl2.SDLK_ESCAPE)
        press(g,sdl2.SDLK_r)
        self.assertEqual(g.pause.state,'menu')
        self.assertTrue(menu_needs_cursor(g))
        self.assertEqual(before,(g.elapsed,g.player.x,g.gear.menu.clock,g.abilities.cooldowns))
        press(g,sdl2.SDLK_ESCAPE)
        self.assertTrue(g.gear.open)
        self.assertIsNone(g.pause.state)

    def test_confirmation_back_dummy_and_resume(self):
        g=MapGame();press(g,sdl2.SDLK_ESCAPE)
        for name in ('settings','controls'):
            click(g,name);self.assertEqual(g.pause.state,'menu')
        click(g,'quit');self.assertEqual(g.pause.state,'confirm')
        press(g,sdl2.SDLK_ESCAPE);self.assertEqual(g.pause.state,'menu')
        click(g,'quit');click(g,'no');self.assertEqual(g.pause.state,'menu')
        click(g,'resume');self.assertIsNone(g.pause.state)
        self.assertFalse(g.inputs.quit_requested)
        press(g,sdl2.SDLK_ESCAPE);click(g,'quit');click(g,'yes')
        self.assertTrue(g.inputs.quit_requested)

    def test_escape_does_not_quit_q_does(self):
        i=InputState()
        for key,wanted in ((sdl2.SDLK_ESCAPE,False),(sdl2.SDLK_q,True)):
            e=sdl2.SDL_Event();e.type=sdl2.SDL_KEYDOWN;e.key.keysym.sym=key
            i.collect([e]);self.assertEqual(i.quit_requested,wanted)

    def test_new_game_returns_home_and_keeps_jade(self):
        from gamtu import HOME
        g=MapGame()
        g.rewards.gold, g.rewards.jade = 65, 12
        press(g,sdl2.SDLK_ESCAPE)
        click(g,'new')
        self.assertEqual(g.pause.state,'new_confirm')
        click(g,'no')
        self.assertEqual(g.rewards.gold,65)
        click(g,'new');press(g,sdl2.SDLK_ESCAPE)
        self.assertEqual(g.pause.state,'menu')
        click(g,'new');click(g,'yes')
        self.assertEqual((g.room_index,g.rewards.gold,g.rewards.jade),(HOME,0,12))
        self.assertIsNone(g.pause.state)
