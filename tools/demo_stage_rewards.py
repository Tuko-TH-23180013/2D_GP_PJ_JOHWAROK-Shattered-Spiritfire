"""SDL stage completion/chest demo; defeat and position fixtures."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import sdl2
from pico2d import pico2d as p2d
from main import MapGame
from tools.check_monster_maps import capture

def main():
    p2d.open_canvas(1280,720,sync=True)
    g=MapGame()
    try:
        for i in (0,1,2,3,6,7,8,9):
            g.enter_room(i)
            for e in g.enemies:
                e.hp=0
                e.on_combat_hit()
            for _ in range(120): g.update(1/60)
            assert len(g.gear.chests)==(2 if i==0 else 1)
            g.player.x,g.player.y = g.stage.boss_entrance.left+50,g.stage.boss_entrance.bottom
            g.inputs.pressed={sdl2.SDLK_f}
            g.update(.01)
            g.inputs.pressed.clear()
            assert g.room_index==i and not g.portal_open
            for chest in g.gear.chests:
                assert any(s.left<=chest.x and chest.x+30<=s.right and s.top==chest.y for s in g.world.solids)
                g.player.x,g.player.y=chest.x,chest.y
                g.player.vy=0
                g.camera.follow(g.player)
                g.draw()
                capture(f'johwarok-stage-reward-{i}-{chest.kind}.png')
                g.inputs.pressed={sdl2.SDLK_f}
                g.update(.01)
                assert g.gear.chest_open is chest
                g.inputs.pressed.clear()
                g.draw()
                p2d.get_events()
                p2d.delay(.3)
                g.inputs.clicks=[(600,460),(640,200)]
                g.update(.01)
                g.inputs.clicks.clear()
                assert chest.claimed
                if chest.delivered_drop and not chest.received:
                    # Existing item: explicitly equip/replace the delivered reward.
                    g.gear.open=True
                    g.gear.pending=chest.delivered_drop
                    g.gear.replace(0,g.player)
                    g.gear.open=False
                assert chest.received
            assert g.portal_open
            g.player.x=g.stage.boss_entrance.left+50
            g.player.y=g.stage.boss_entrance.bottom
            g.inputs.pressed={sdl2.SDLK_f}
            g.update(.01)
            assert g.room_index==i+1
            print('PASS: stage reward/claim/portal',i,flush=True)
    finally:
        g.release_assets()
        p2d.close_canvas()

if __name__=='__main__': main()
