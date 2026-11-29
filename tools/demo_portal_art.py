"""Actual SDL reward interaction to portal reveal; defeat/location fixtures."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import sdl2
from pico2d import pico2d as p2d
from main import MapGame
from tools.check_monster_maps import capture
from Ui.HUD.minimap import chest_markers

def main():
    p2d.open_canvas(1280,720,sync=True)
    g=MapGame()
    try:
        for enemy in g.enemies:
            enemy.hp=0
            enemy.on_combat_hit()
        for _ in range(120):g.update(1/60)
        assert len(chest_markers(g))==2
        portal=g.stage.boss_entrance
        g.player.x,g.player.y=portal.left-270,portal.bottom
        g.update(1/60)
        g.camera.follow(g.player)
        g.draw()
        capture('johwarok-portal-dormant.png')
        assert not g.portal_open and g.portal_visual.progress==0
        for chest in g.gear.chests:
            g.player.x,g.player.y=chest.x,chest.y
            g.camera.follow(g.player)
            g.draw()
            capture(f'johwarok-chest-{chest.kind}-player-overlap.png')
        for chest in g.gear.chests:
            g.player.x,g.player.y=chest.x,chest.y
            g.inputs.pressed={sdl2.SDLK_f}
            g.update(.01)
            assert g.gear.chest_open is chest
            assert chest.opened and not chest.claimed
            assert len(chest_markers(g))==sum(not c.opened for c in g.gear.chests)
            g.inputs.pressed={sdl2.SDLK_TAB}
            g.update(.01)
            assert g.gear.chest_open is None and not chest.received
            g.draw()
            capture(f'johwarok-chest-{chest.kind}-minimap-opened.png')
            g.inputs.pressed={sdl2.SDLK_f}
            g.update(.01)
            assert g.gear.chest_open is chest
            g.inputs.pressed.clear()
            for tick in range(35):
                p2d.get_events()
                g.update(1/60)
                g.draw()
                if tick in (8,30):capture(f'johwarok-chest-{chest.kind}-opening-{tick}.png')
                p2d.delay(.012)
            g.inputs.clicks=[(600,460),(640,200)]
            g.update(.01)
            g.inputs.clicks.clear()
            assert chest.received
            for tick in range(40):
                p2d.get_events()
                g.update(1/60)
                g.draw()
                if tick==15:capture(f'johwarok-chest-{chest.kind}-take.png')
                p2d.delay(.012)
        g.player.x,g.player.y=portal.left-270,portal.bottom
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
        print('PASS: chest markers spawn / open / cancel / reward claim / reveal / F / reset',flush=True)
    finally:
        g.release_assets()
        p2d.close_canvas()

if __name__=='__main__':main()
