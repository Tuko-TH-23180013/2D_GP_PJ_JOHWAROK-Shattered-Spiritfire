"""Actual SDL rendering: common Korean text in HUD, equipment, pause and dialogue."""
from pathlib import Path
import sys,tempfile,shutil
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from pico2d import pico2d as p
import sdl2
from main import MapGame,poll_events
from tools.demo_pause import capture
from Ui.HUD.typography import font_source,regular_face


def main():
    p.open_canvas(1280,720,sync=True);g=MapGame();present=p.update_canvas
    out=Path(__file__).resolve().parents[1]/'Ui/HUD/typography_runtime';out.mkdir(exist_ok=True)
    def frames(count,name):
        for i in range(count):
            list(poll_events());g.inputs.collect([]);g.update(1/60);g.draw()
            if i==count-1:
                capture(name+'.png');shutil.copyfile(Path(tempfile.gettempdir())/(name+'.png'),out/(name+'.png'))
            present();p.delay(.016)
    try:
        p.update_canvas=lambda:None
        g.enter_room(4);frames(65,'play')
        print('FONT',font_source()[0].name,'FACE',regular_face(font_source()[0]),flush=True)
        g.gear.equipment.slots[:]=['fang','red_knot','mirror','guard_knot']
        g.player.refresh_stats()
        g.inputs.pressed={sdl2.SDLK_TAB};g.update(.02);frames(65,'equipment')
        g.inputs.mouse=(160,395);frames(40,'skill-tooltip')
        g.inputs.mouse=(-1,-1)
        g.inputs.pressed={sdl2.SDLK_ESCAPE};g.update(.02);frames(65,'pause')
        g.inputs.pressed={sdl2.SDLK_ESCAPE};g.update(.02)
        g.gear.open=False;g.gear.menu.progress=0
        g.enter_room(6,play_intro=True)
        entry_hp=g.player.hp
        frames(170,'dialogue');frames(430,'transformed');frames(55,'combat')
        assert g.intro is None and g.player.hp==entry_hp
        print('PASS common typography / equipment / pause / dialogue / combat return',flush=True)
    finally:p.update_canvas=present;g.release_assets();p.close_canvas()


if __name__=='__main__':main()
