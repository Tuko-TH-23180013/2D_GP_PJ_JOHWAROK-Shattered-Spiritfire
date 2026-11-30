"""실제 SDL 창에 위치와 입력을 주입해 세 판매대의 거래를 시연한다."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import sdl2
from pico2d import pico2d as p
from main import MapGame, poll_events
from shop import STALLS
from tools.demo_pause import capture


def main():
    p.open_canvas(1280,720,sync=True)
    present = p.update_canvas
    game = MapGame()
    try:
        p.update_canvas = lambda: None
        game.enter_room(4,hp=40)
        game.rewards.gold = 100
        for key,(pos,_) in STALLS.items():
            game.player.x = pos-game.player.width/2
            game.camera.follow(game.player)
            if key=='draw':
                for slot in range(1,len(game.gear.equipment.slots)):
                    game.gear.equipment.equip(slot,'fang')
                game.player.refresh_stats()
            for tick in range(86):
                game.inputs.collect(e for e in poll_events() if e.type==sdl2.SDL_QUIT)
                if game.inputs.quit_requested:
                    return
                if tick==20:
                    game.inputs.pressed.add(sdl2.SDLK_f)
                if tick==33 and key=='items':
                    game.inputs.clicks=[(575,543)]
                if tick==42:
                    game.inputs.clicks=[(350 if key=='items' else 640,350)]
                if tick==60 and key=='draw':
                    assert game.gear.open and game.gear.pending is not None
                if tick==60 and key=='items':
                    assert not game.gear.open and game.gear.pending is None
                    assert game.gear.equipment.slots[game.gear.menu.selected]
                if tick==82 and (game.gear.open or game.shop_menu):
                    game.inputs.pressed.add(sdl2.SDLK_ESCAPE if game.shop_menu else sdl2.SDLK_TAB)
                game.update(1/60)
                game.draw()
                if key=='draw' and tick==81:
                    assert game.shop_menu=='draw_result'
                    capture('market-relic-result.png')
                if tick==29 and key in ('cook','merchant'):
                    assert game.shops[4].chat_turn[key]==1
                    capture(f'gamtu-shop-chat-{key}.png')
                if tick in (12,60):
                    capture(f'gamtu-shop-{key}-{tick}.png')
                present()
                p.delay(.015)
        assert game.rewards.gold==10 and game.player.hp==80 and game.shops[4].draws==1
        assert game.shops[4].rolls==1 and any(game.gear.equipment.slots)
        from map_route import ROOMS
        game.revive_available=False
        game.enter_room(next(i for i,r in enumerate(ROOMS) if r.category=="shop"))
        assert game.revive_available
        game.rewards.gain('gold',10)
        game.rewards.gain('jade',2)
        assert game.stage.category=='shop' and game.saved_room==game.room_index
        assert not game.shops[game.room_index].meal_sold
        game.player.x=650
        game.camera.follow(game.player)
        game.draw()
        capture('gamtu-root-market.png')
        present()
        p.delay(1)
        print('PASS meal, purchase, reroll, close')
    finally:
        p.update_canvas=present
        game.release_assets()
        p.close_canvas()


if __name__=='__main__':
    main()
