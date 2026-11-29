"""필드 장착/변환/이동 정산 실제 SDL 시연. 방 클리어와 배치는 fixture."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import sdl2
from pico2d import pico2d as p2d
from main import MapGame,poll_events
from tools.demo_combat_skills import event
from tools.demo_pause import capture
import growth_settings as cfg


def main():
    p2d.open_canvas(1280,720,sync=True)
    g=MapGame();present=p2d.update_canvas
    try:
        p2d.update_canvas=lambda:None
        g.enter_room(2);g.enemies.clear();g.encounters.completed=len(g.stage.encounters)
        g.encounters.cleared=set(range(len(g.stage.encounters)))
        g.gear.award(g);c=g.gear.chests[0]
        g.player.x,g.player.y=c.x,c.y
        # 실제 F 입력으로 열기. 선택하지 않아도 포탈이 열린다.
        event(sdl2.SDLK_f,True)
        g.inputs.collect(poll_events());g.update(1/60)
        assert c.opened and g.portal_open and not c.claimed
        event(sdl2.SDLK_f,False)
        g.gear.chest_open=None;g.gear.presentation.chest=None
        g.gear.equipment.slots=['fang']*4
        d=g.gear.add_drop('mirror',g.player)
        for tick in range(180):
            if tick==75:
                g.player.x=d.x-10;g.player.y=d.y
                event(sdl2.SDLK_f,True)
            if tick==140:event(sdl2.SDLK_f,False)
            g.inputs.collect(poll_events());g.update(1/60);g.draw()
            if tick in (35,110):capture('johwarok-item-drop-'+str(tick)+'.png')
            present();p2d.delay(.016)
        assert d.consumed and g.rewards.gold==cfg.CONVERT_GOLD
        extra=g.gear.add_drop('bell',g.player)
        g.player.x=g.stage.boss_entrance.left+50;g.player.y=g.stage.boss_entrance.bottom
        event(sdl2.SDLK_f,True)
        g.inputs.collect(poll_events());g.update(1/60)
        assert g.room_index==3 and extra.consumed
        assert g.rewards.gold==3*cfg.CONVERT_GOLD
        print('PASS: F open unlock / full inventory ground / hold convert / portal banks ground+unclaimed')
    finally:
        p2d.update_canvas=present;g.release_assets();p2d.close_canvas()


if __name__=='__main__':main()
