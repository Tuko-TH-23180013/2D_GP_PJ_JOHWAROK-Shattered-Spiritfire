"""Actual SDL loop; timing/placement and successful stagger use stated fixtures."""
from pathlib import Path
import sys,tempfile,shutil
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from pico2d import pico2d as p2d
from main import MapGame,poll_events
from attack import Attack,AttackData
from tools.demo_pause import capture


def main():
    p2d.open_canvas(1280,720,sync=True)
    g=MapGame();present=p2d.update_canvas
    out=Path(__file__).resolve().parents[1]/'Sprite_sheet/Monster/mid/hahoe_spirit_v1/runtime'
    out.mkdir(exist_ok=True)
    try:
        p2d.update_canvas=lambda:None
        for case in ('success','failure'):
            g.enter_room(6);g.boss.x=700;g.player.x=650;g.player.y=100;g.player.grounded=True
            g.boss.cooldown=0;g.boss.spirit.cooldown=0
            g.boss.spirit.rng.seed(7)
            seen=set()
            for tick in range(950):
                if case=='success' and tick==100:
                    # 강인도 90 공격 fixture; 실제 CombatSystem의 피해/다운 경로 사용.
                    g.player.facing=1
                    a=Attack(g.player,AttackData('check',0,.1,0,1,g.boss.stagger_limit,160,100))
                    g.combat.begin_frame();g.combat.resolve([a],[g.boss])
                g.inputs.collect(poll_events());g.update(1/60);g.draw()
                mode=g.boss.spirit.mode;a=g.boss.attack
                label=None
                if tick==70:label='charge'
                if case=='failure' and tick==270:label='charge-full'
                if case=='success' and tick==110:label='down'
                if mode=='BURST' and a.phase=='STARTUP' and a.elapsed>a.data.startup*.65:label='warning-'+str(a.index)
                if mode=='BURST' and a.phase=='ACTIVE':label='cut-'+str(a.index)
                if label and label not in seen:
                    name='hahoe-spirit-'+case+'-'+label+'.png';capture(name)
                    shutil.copyfile(Path(tempfile.gettempdir())/name,out/name);seen.add(label)
                present();p2d.delay(.016)
                if case=='success' and tick==120:
                    assert g.boss.state=='DOWN' and not g.boss.invulnerable
                    break
                if case=='failure' and tick>600 and mode is None:
                    assert not g.boss.invulnerable
                    break
            if case=='failure':assert {'cut-'+str(i) for i in range(5)}<=seen,seen
            print('PASS',case,'player HP',g.player.hp,flush=True)
    finally:
        p2d.update_canvas=present;g.release_assets();p2d.close_canvas()


if __name__=='__main__':main()
