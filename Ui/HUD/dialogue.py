"""배경과 분리한 공통 대사창. 인물의 발 위로 패널이 올라오지 않는다."""
from pico2d import pico2d as p
import sdl2


def draw(hud,speaker,line,*,speaker_en=None,line_en=None,opacity=1.):
    alpha=max(0,min(1,opacity))
    if not alpha:return
    offset=-6*(1-alpha)
    sdl2.SDL_SetRenderDrawBlendMode(p.renderer,sdl2.SDL_BLENDMODE_BLEND)
    p.draw_rectangle(338,24+offset,942,130+offset,0,0,0,a=round(55*alpha),filled=True)
    p.draw_rectangle(344,30+offset,936,128+offset,13,19,29,a=round(238*alpha),filled=True)
    p.draw_rectangle(344,30+offset,936,128+offset,139,120,92,a=round(190*alpha))
    p.draw_line(370,92+offset,910,92+offset,69,76,86,a=round(160*alpha))
    for x,d in ((344,1),(936,-1)):
        p.draw_line(x,128+offset,x+d*16,128+offset,184,157,112,a=round(220*alpha))
    hud.text(375,108+offset,speaker,speaker_en,color=(202,181,145),font=hud.small,opacity=alpha)
    hud.text(640,65+offset,line,line_en,color=(235,234,226),font=hud.dialogue,centered=True,opacity=alpha)
