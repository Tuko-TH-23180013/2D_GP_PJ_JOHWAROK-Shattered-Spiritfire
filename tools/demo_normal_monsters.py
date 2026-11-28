"""일반 7종 자세/예고 실제 SDL 시연. 상태 주입 fixture이며 수동 전투와 구분."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from pico2d import pico2d as p2d
from main import MapGame
from monsters import Monster, SPECS
from attack import Attack
import sdl2
from tools.check_monster_maps import capture


def main():
    p2d.open_canvas(1280,720,sync=True)
    game = MapGame()
    present = p2d.update_canvas
    try:
        p2d.update_canvas = lambda: None
        game.enter_room(4)
        game.player.x = 220
        game.player.y = 100
        game.player.grounded = True
        game.enemies = [Monster(k,320+i*103,120 if k in ('sotdae','ember') else 100)
                        for i,k in enumerate(SPECS)]
        game.camera.x = 180
        for pose in range(9):
            for m in game.enemies:
                m.hp = m.max_hp
                m.hitstun_remaining = 0
                m.attack = None
                m.facing = 1
                m.state = 'CHASE' if pose == 1 else 'IDLE'
                if 2 <= pose <= 5:
                    m.attack = Attack(m,m.spec.attack)
                    m.dive_velocity = (300,-80)
                    d = m.attack.data
                    m.attack.elapsed = {2:d.startup*.2,3:d.startup*.75,
                                        4:d.startup+d.active*.5,5:d.startup+d.active+.02}[pose]
                elif pose == 6:
                    m.hitstun_remaining = .5
                elif pose >= 7:
                    m.hp = 0
                    m.death_age = .1 if pose == 7 else .5
            for tick in range(35):
                p2d.get_events()
                game.draw()
                if tick == 15:
                    capture(f'johwarok-normal-detail-{pose}.png')
                present()
                p2d.delay(.016)
        game.enter_room(4)
        game.player.x = 500
        m = Monster('jangseung',550)
        m.hp = m.max_hp = 1000  # 연속 피격 관찰용 fixture
        game.enemies = [m]
        hit_seen = False
        for tick in range(180):
            p2d.get_events()
            game.inputs.collect([])
            if tick%18 == 0:
                game.inputs.pressed.add(sdl2.SDLK_x)
            game.update(1/60)
            game.draw()
            if m.hitstun_remaining > 0:
                hit_seen = True
                assert m.attack is None and m.stagger == m.stagger_remaining == 0
            if tick == 100:
                capture('johwarok-normal-no-stagger.png')
            present()
            p2d.delay(.016)
        assert hit_seen and m.stagger_limit is None
        game.enter_room(4)
        game.player.x = 400
        game.enemies = [Monster('ember',700,120)]
        shot_seen = False
        for tick in range(120):
            p2d.get_events()
            game.inputs.collect([])
            game.update(1/60)
            shot_seen |= bool(game.projectiles)
            game.draw()
            if tick in (20,45):
                capture(f'johwarok-ember-direction-{tick}.png')
            present()
            p2d.delay(.016)
        assert shot_seen
        print('PASS: SDL 7 x 9 poses; live combo hitstun without stagger')
        print('PASS: isolated ember short warning then real projectile emission')
    finally:
        p2d.update_canvas = present
        game.release_assets()
        p2d.close_canvas()


if __name__ == '__main__':
    main()
