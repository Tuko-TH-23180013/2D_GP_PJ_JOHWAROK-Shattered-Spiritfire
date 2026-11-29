"""실제 게임에서 각 NPC의 혼잣말과 F 대화를 연속 시연한다."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import sdl2
from pico2d import pico2d as p
from main import MapGame,poll_events
from gamtu import HOME,RESIDENTS
from shop import STALLS
from npc_idle import FIRST_LINE,idle_line
from npc_dialogue import CAST
from tools.demo_pause import capture


def main():
    p.open_canvas(1280,720,sync=True)
    game = MapGame()
    present = p.update_canvas
    try:
        p.update_canvas = lambda: None
        for key,pos,room in ([(npc.asset,npc.x,HOME) for npc in RESIDENTS]
                             + [(key,STALLS[key][0],4) for key in ('cook','merchant')]):
            game.enter_room(room)
            game.life = None
            game.player.x = pos-game.player.width/2
            game.elapsed = game.room_started_at+FIRST_LINE[key]-.5
            for tick in range(110):
                game.inputs.collect(e for e in poll_events() if e.type==sdl2.SDL_QUIT)
                if game.inputs.quit_requested:
                    return
                if tick==75:
                    game.inputs.pressed.add(sdl2.SDLK_f)
                game.update(1/60)
                game.draw()
                if tick==60:
                    assert idle_line(key,game.elapsed-game.room_started_at)==CAST[key]['idle'][0]
                    capture('npc-idle-'+key+'.png')
                if tick==88:
                    line = game.resident_line if room==HOME else game.shop_message
                    assert line in CAST[key]['talk'] and line not in CAST[key]['idle']
                    capture('npc-talk-'+key+'.png')
                present()
                p.delay(.015)
        print('PASS four NPCs: idle and interaction')
    finally:
        p.update_canvas = present
        game.release_assets()
        p.close_canvas()


if __name__=='__main__':
    main()
