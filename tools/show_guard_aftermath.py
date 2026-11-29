"""Actual game rendering of narrative props. Camera/player positions are fixtures."""
from pathlib import Path
import sys,tempfile,shutil
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from pico2d import pico2d as p
from main import MapGame,poll_events
from guard_aftermath import placements
from tools.demo_pause import capture


def main():
    p.open_canvas(1280,720,sync=True);g=MapGame();present=p.update_canvas
    out=Path(__file__).resolve().parents[1]/'Sprite_sheet/Environment/guard_aftermath_v1/runtime'
    out.mkdir(exist_ok=True)
    try:
        p.update_canvas=lambda:None
        for index in range(7):
            g.enter_room(index)
            props=placements(g.stage)
            selected=props[-2] if index==5 else props[min(1,len(props)-1)]
            g.player.x=max(0,selected.x-140);g.player.y=selected.y;g.player.grounded=True
            # 소품 확인용 AI 대기 fixture. 실제 게임 렌더링과 카메라 사용.
            for actor in g.enemies+([g.boss] if g.boss else []):actor.cooldown=999
            for tick in range(65):
                list(poll_events());g.inputs.collect([])
                g.update(1/60);g.draw()
                if tick==45:
                    name='aftermath-'+str(index)+'.png';capture(name)
                    shutil.copyfile(Path(tempfile.gettempdir())/name,out/name)
                present();p.delay(.016)
            print('PASS narrative props',index,len(props),flush=True)
    finally:p.update_canvas=present;g.release_assets();p.close_canvas()


if __name__=='__main__':main()
