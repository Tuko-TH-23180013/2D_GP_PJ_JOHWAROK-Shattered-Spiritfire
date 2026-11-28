"""Actual SDL reward interaction to portal reveal; defeat/location fixtures."""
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
        for enemy in g.enemies:
            enemy.hp=0
            enemy.on_combat_hit()
        for _ in range(120):g.update(1/60)
        portal=g.stage.boss_entrance
        g.player.x,g.player.y=portal.left-110,portal.bottom
        g.update(1/60)
        g.camera.follow(g.player)
        g.draw()
        capture('johwarok-portal-dormant.png')
        assert not g.portal_open and g.portal_visual.progress==0
        for chest in g.gear.chests:
            g.player.x,g.player.y=chest.x,chest.y
            g.inputs.pressed={sdl2.SDLK_f}
            g.update(.01)
            assert g.gear.chest_open is chest
            g.inputs.pressed.clear()
            g.inputs.clicks=[(600,460),(640,200)]
            g.update(.01)
            g.inputs.clicks.clear()
            assert chest.received
        g.player.x,g.player.y=portal.left-110,portal.bottom
        for tick in range(90):
            p2d.get_events()
            g.update(1/60)
            g.draw()
            if tick in (20,65):capture(f'johwarok-portal-open-{tick}.png')
        assert g.portal_open and g.portal_visual.progress==1
        g.player.x=portal.left+40
        g.inputs.pressed={sdl2.SDLK_f}
        g.update(.01)
        assert g.room_index==1 and g.portal_visual.progress==0
        print('PASS: dormant / reward claim / reveal / active / F / reset',flush=True)
    finally:
        g.release_assets()
        p2d.close_canvas()

if __name__=='__main__':main()
