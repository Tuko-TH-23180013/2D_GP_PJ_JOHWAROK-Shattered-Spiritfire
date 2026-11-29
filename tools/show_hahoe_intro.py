"""Actual SDL presentation; room/input setup is injected, timeline/rendering are real."""
from pathlib import Path
import sys,tempfile,shutil
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from pico2d import pico2d as p
import sdl2
from main import MapGame,poll_events
from tools.demo_pause import capture
from hahoe_intro import ROOT


def main():
    p.open_canvas(1280,720,sync=True);g=MapGame();present=p.update_canvas
    out=ROOT/'runtime';out.mkdir(exist_ok=True)
    try:
        p.update_canvas=lambda:None
        g.enter_room(6,play_intro=True)
        for tick in range(730):
            list(poll_events());g.inputs.collect([])
            # ESC pause and resume: timestamps/HP must remain unchanged.
            if tick in (190,230):g.inputs.pressed={sdl2.SDLK_ESCAPE}
            if tick==190:paused_age=g.intro.age
            g.update(1/60);g.draw()
            if tick==229:assert g.intro.age==paused_age
            if tick in (80,170,215,355,470,570,710):
                name='intro-'+str(tick)+'.png';capture(name)
                shutil.copyfile(Path(tempfile.gettempdir())/name,out/name)
            present();p.delay(.016)
        assert g.intro is None and g.player.hp==g.player.max_hp
        assert 'hahoe' in g.seen_intros
        print('PASS full intro / ESC pause / camera restore / no damage',flush=True)
        g.enter_room(6,play_intro=True);assert g.intro.short
        for tick in range(180):
            list(poll_events());g.inputs.collect([]);g.update(1/60);g.draw();present();p.delay(.016)
        assert g.intro is None
        print('PASS short retry',flush=True)
        g.seen_intros.clear();g.enter_room(6,play_intro=True)
        for tick in range(140):
            list(poll_events());g.inputs.collect([])
            g.inputs.held={sdl2.SDLK_f} if tick<70 else set()
            g.update(1/60);g.draw();present();p.delay(.016)
        assert g.intro is None and not g.inputs.held
        print('PASS hold F skip / input clearing',flush=True)
    finally:
        p.update_canvas=present;g.release_assets();p.close_canvas()


if __name__=='__main__':main()
