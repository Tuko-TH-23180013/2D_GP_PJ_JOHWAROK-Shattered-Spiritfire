"""One reusable SDL target for fading/sliding the equipment panel."""
import sdl2
from pico2d import pico2d as p2d


class EquipmentCanvas:
    def __init__(self):
        self.texture = sdl2.SDL_CreateTexture(p2d.renderer, sdl2.SDL_PIXELFORMAT_RGBA8888,
                                            sdl2.SDL_TEXTUREACCESS_TARGET, 1280, 720)
        if not self.texture:
            raise RuntimeError(sdl2.SDL_GetError())
        sdl2.SDL_SetTextureBlendMode(self.texture, sdl2.SDL_BLENDMODE_BLEND)

    def close(self):
        if self.texture:
            sdl2.SDL_DestroyTexture(self.texture)
            self.texture = None

    def draw(self, render, progress, offset):
        previous = sdl2.SDL_GetRenderTarget(p2d.renderer)
        try:
            sdl2.SDL_SetRenderTarget(p2d.renderer, self.texture)
            sdl2.SDL_SetRenderDrawColor(p2d.renderer, 0, 0, 0, 0)
            sdl2.SDL_RenderClear(p2d.renderer)
            render()
        finally:
            sdl2.SDL_SetRenderTarget(p2d.renderer, previous)
        sdl2.SDL_SetTextureAlphaMod(self.texture, round(255*min(1, progress*2)))
        destination = sdl2.SDL_Rect(0, -offset, 1280, 720)
        sdl2.SDL_RenderCopy(p2d.renderer, self.texture, None, destination)
