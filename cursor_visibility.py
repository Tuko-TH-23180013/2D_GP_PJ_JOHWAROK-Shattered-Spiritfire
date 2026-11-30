"""Show the pointer only for mouse-driven menus in the game window."""
import sdl2

def menu_needs_cursor(game):
    if getattr(game,'shop_menu',None):
        from shop import VOICES
        return game.shop_menu not in VOICES
    if getattr(game,'archive_open',False) or getattr(game,'departure_open',False):
        return True
    if getattr(getattr(game,'pause',None),'state',None) is not None:
        return True
    gear=getattr(game,'gear',None)
    if gear is None or game.player.hp<=0 or getattr(game,'life',None) is not None:
        return False
    if gear.presentation.taking:
        return False
    return bool(gear.open or gear.menu.progress > 0 or gear.chest_open is not None)

def sync_cursor(game,window):
    # Keep the desktop pointer usable after leaving the game window.
    focused=bool(sdl2.SDL_GetWindowFlags(window)&sdl2.SDL_WINDOW_MOUSE_FOCUS)
    wanted=sdl2.SDL_ENABLE if not focused or menu_needs_cursor(game) else sdl2.SDL_DISABLE
    if sdl2.SDL_ShowCursor(sdl2.SDL_QUERY)!=wanted:
        sdl2.SDL_ShowCursor(wanted)
