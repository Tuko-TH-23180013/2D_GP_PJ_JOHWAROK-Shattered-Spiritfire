"""Actual SDL combat loop with placed actors and forced skill starts for visual review."""
from pathlib import Path
import sys,tempfile,shutil
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from pico2d import pico2d as p2d
from main import MapGame,poll_events
from tools.demo_pause import capture


def main():
    p2d.open_canvas(1280,720,sync=True)
    g=MapGame();present=p2d.update_canvas
    out=Path(__file__).resolve().parents[1]/'Sprite_sheet/Monster/mid/hahoe_fx_v2/runtime'
    out.mkdir(exist_ok=True)
    try:
        p2d.update_canvas=lambda:None
        for case in ('combo','draw','sweep'):
            g.enter_room(6);g.boss.x=700;g.player.x=820;g.player.y=100;g.player.grounded=True
            g.boss.facing=1
            if case=='combo':g.boss.begin_cut(0)
            elif case=='draw':g.boss.begin_draw(g.world)
            else:g.boss.begin_sweep(g.world)
            seen=set()
            for tick in range(190):
                g.inputs.collect(poll_events());g.update(1/60);g.draw()
                a=g.boss.attack;label=None
                if a and a.phase=='ACTIVE' and a.elapsed-a.data.startup>a.data.active*.4:
                    label='active-'+str(g.boss.combo_index)
                if case=='sweep' and g.projectiles:label='projectiles'
                if label and label not in seen:
                    name=case+'-'+label+'.png';capture(name)
                    shutil.copyfile(Path(tempfile.gettempdir())/name,out/name);seen.add(label)
                present();p2d.delay(.016)
                if tick>100 and g.boss.attack is None:break
            assert seen and g.player.hp<100,(case,seen,g.player.hp)
            print('PASS',case,'HP',g.player.hp,seen,flush=True)
    finally:
        p2d.update_canvas=present;g.release_assets();p2d.close_canvas()


if __name__=='__main__':main()
