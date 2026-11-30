"""Replay two unupgraded, single-form runs through the live final arena."""
import random
import sys
from collections import Counter
from pathlib import Path

import sdl2
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from play_mode import MapGame
from pico2d import pico2d as canvas
from tools.demo_pause import capture


def fight(form, show, observe_first_cycle=False):
    game = MapGame()
    game.enter_room(12, weapon=form, play_intro=True)
    boss, hero = game.boss, game.player
    assert hero.weapon == form
    random.seed(42)
    previous = set()
    counters = Counter()
    windows = {1: [], 2: []}
    captures = set()
    last = None
    lowest_hp=hero.hp
    binds=0
    was_binding=False
    for tick in range(60*600):
        if boss.binding and not was_binding:
            binds+=1
        was_binding=bool(boss.binding)
        attack = boss.attack
        keys = set()
        x = hero.x + hero.width/2
        center = boss.x + boss.width/2
        destination = center - 14
        if attack is not last:
            last = attack
            clean = True
            counter_started = None
            counted = False
            if attack:
                counters[(boss.phase_number,attack.move)] += 1
        if attack and attack.move in ('ROOTS','SHADOW') and attack.phase != 'RECOVERY':
            destination = attack.safe
        if attack and attack.move == 'STEP' and hero.grounded:
            if attack.data.startup+.14 <= attack.elapsed <= attack.data.startup+.21:
                keys.add(sdl2.SDLK_c)
        if attack and attack.move in ('BITE','GRASP','ROOT_TAP') and attack.phase in ('STARTUP','ACTIVE'):
            zone,=attack.zones
            destination=zone.left-36 if x<(zone.left+zone.right)/2 else zone.right+36
        if attack and attack.move == 'QUAKE' and hero.grounded:
            arrival = attack.data.startup + abs(x-attack.center)*attack.data.active/attack.arena
            if arrival-.20 <= attack.elapsed < arrival-.12:
                keys.add(sdl2.SDLK_c)
        if abs(destination-x)>4:
            keys.add(sdl2.SDLK_RIGHT if destination>x else sdl2.SDLK_LEFT)
        # Keep recovery starts attributable to an actual input after the active attack.
        observing = observe_first_cycle and not counters[(1,'QUAKE')]
        if not observing and not boss.scene and not boss.binding and (not attack or attack.phase=='RECOVERY') and tick%6==0:
            keys.add(sdl2.SDLK_x)
        game.inputs.held = keys
        game.inputs.pressed = keys-previous
        game.inputs.released = previous-keys
        previous = keys
        hp, enemy_hp, phase = hero.hp,boss.hp,boss.phase_number
        recovery = attack and attack.phase=='RECOVERY'
        if recovery and counter_started is None and sdl2.SDLK_x in game.inputs.pressed and hero.attack is None:
            counter_started = tick
        game.update(1/60)
        if boss.hp>0:
            lowest_hp=min(lowest_hp,hero.hp)
        if hero.hp<hp:
            clean=False
            print("hit", form, round(tick/60,1),boss.pattern, round(x),round(hero.y),hero.hp)
        if recovery and clean and counter_started is not None and not counted and boss.hp<enemy_hp:
            windows[phase].append((attack.move, round((tick-counter_started+1)/60,2),
                                   round(attack.data.startup+attack.data.active+attack.data.recovery-attack.elapsed,2)))
            counted=True
            if show and not observe_first_cycle and phase not in captures:
                game.draw()
                capture(f'tree-counter-{form}-{phase}.png')
                captures.add(phase)
        if show and tick%12==0:
            game.draw()
            canvas.get_events()
        if hero.hp<=0 or game.victory:
            print(form,'clear',game.victory,'seconds',round(tick/60,1),'lowest hp',lowest_hp,'binds',binds,'boss',boss.hp,
                  'patterns',dict(counters),'counterhits', {k:(len(v),v[:5]) for k,v in windows.items()},flush=True)
            if game.visuals:game.release_assets()
            return game.victory and binds>0 and all(windows.values())
    return False


if __name__=='__main__':
    show='--show' in sys.argv
    if show:canvas.open_canvas(1280,720,sync=False)
    try:
        results = [fight(form,show) for form in ('basic','giant')]
        results.append(fight('basic',show,observe_first_cycle=True))
        assert all(results)
    finally:
        if show:canvas.close_canvas()
