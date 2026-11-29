"""Actual SDL entry gate and arena preview; position is a fixture, F is SDL input."""
from pathlib import Path
import sys,tempfile,shutil
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import sdl2
from pico2d import pico2d as p
from main import MapGame,poll_events
from tools.demo_combat_skills import event
from tools.demo_pause import capture


def main():
    p.open_canvas(1280,720,sync=True);g=MapGame();present=p.update_canvas
    out=Path(__file__).resolve().parents[1]/'Sprite_sheet/Environment/hahoe_precinct_v1/runtime'
    out.mkdir(exist_ok=True)
    try:
        p.update_canvas=lambda:None;g.enter_room(5)
        for tick in range(460):
            if tick==70:g.player.x=g.stage.boss_entrance.left+10
            if tick==140:event(sdl2.SDLK_f,True)
            if tick==141:event(sdl2.SDLK_f,False)
            # 자동 전환 검증 중 다른 창에서 입력한 R 등이 새 판을 시작하지 않도록 F만 수집.
            g.inputs.collect(e for e in poll_events() if e.type not in (sdl2.SDL_KEYDOWN,sdl2.SDL_KEYUP)
                             or e.key.keysym.sym==sdl2.SDLK_f)
            g.update(1/60);g.draw()
            if tick in (50,130,180,220,300):
                name='precinct-'+str(tick)+'.png';capture(name)
                shutil.copyfile(Path(tempfile.gettempdir())/name,out/name)
            present();p.delay(.016)
        assert g.room_index==6 and g.boss is not None
        print('PASS empty approach, F gate animation, arena transition',flush=True)
    finally:p.update_canvas=present;g.release_assets();p.close_canvas()


if __name__=='__main__':main()
