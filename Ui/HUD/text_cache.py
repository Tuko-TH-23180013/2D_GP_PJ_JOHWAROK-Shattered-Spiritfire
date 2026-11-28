"""Bounded SDL text cache; white glyphs are tinted for text and shadow."""
from collections import OrderedDict
import sdl2
from sdl2.sdlttf import TTF_RenderUTF8_Blended
from pico2d import pico2d as p2d


class TextCache:
    def __init__(self,limit=512):
        self.limit=limit
        self.images=OrderedDict()

    def get(self,font,value):
        key=(id(font),value)
        if key not in self.images:
            surface=TTF_RenderUTF8_Blended(font.font,value.encode('utf-8'),sdl2.SDL_Color(255,255,255,255))
            if not surface:raise RuntimeError('HUD text rasterization failed')
            try:texture=sdl2.SDL_CreateTextureFromSurface(p2d.renderer,surface)
            finally:sdl2.SDL_FreeSurface(surface)
            if not texture:raise RuntimeError('HUD text texture allocation failed')
            self.images[key]=p2d.Image(texture)
            if len(self.images)>self.limit:self.images.popitem(last=False)
        self.images.move_to_end(key)
        return self.images[key]

    def draw(self,font,value,x,y,color,centered):
        image=self.get(font,value)
        cx=round(x) if centered else round(x)+image.w/2
        sdl2.SDL_SetTextureColorMod(image.texture,10,12,21)
        image.draw(cx+1,round(y)-1)
        sdl2.SDL_SetTextureColorMod(image.texture,*color)
        image.draw(cx,round(y))
