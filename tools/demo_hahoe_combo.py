"""실제 중간보스 방 자동 시연. 배치/체력/다운·사망만 fixture, 연격은 실제 AI."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from pico2d import pico2d as p2d
from main import MapGame,poll_events
from tools.demo_pause import capture
from hahoe_visual import pose


def main():
    p2d.open_canvas(1280,720,sync=True)
    g=MapGame();present=p2d.update_canvas
    try:
        p2d.update_canvas=lambda:None
        g.enter_room(5);g.player.x=700;g.player.y=100;g.player.grounded=True
        g.player.hp=100
        g.boss.x=980;g.boss.cooldown=.7
        seen=set();frames=set();lowest_hp=g.player.hp
        for tick in range(520):
            g.inputs.collect(poll_events())
            if tick==300:
                g.boss.stagger_remaining=2;g.boss.on_combat_hit()
            if tick==480:g.boss.hp=0;g.boss.on_combat_hit()
            g.update(1/60);g.draw()
            lowest_hp=min(lowest_hp,g.player.hp)
            frames.add(pose(g.boss))
            state=(g.boss.combo_index,g.boss.state)
            if state not in seen and g.boss.state in ('STARTUP','ACTIVE','DOWN','WAKE','APPROACH'):
                capture('johwarok-hahoe-'+str(state[0])+'-'+state[1]+'.png');seen.add(state)
            if tick==510:capture('johwarok-hahoe-death.png')
            present();p2d.delay(.016)
        assert (0,'ACTIVE') in seen and (1,'ACTIVE') in seen,seen
        assert any(name=='reactions' for name,i in frames)
        assert 0<lowest_hp<100  # 처치 후 기존 보상 회복과 분리해 실제 피격 확인.
        print('PASS: actual room AI two-hit combo, damage, down/wake/death. Frames seen:',len(frames))
    finally:
        p2d.update_canvas=present;g.release_assets();p2d.close_canvas()


if __name__=='__main__':main()
