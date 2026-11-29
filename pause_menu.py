"""Modal pause stack. Dummy buttons deliberately have no gameplay action."""
import sdl2


class PauseMenu:
    def __init__(self):
        self.state=None

    def back(self):
        self.state='menu' if self.state in ('confirm','new_confirm') else None

    def buttons(self):
        if self.state in ('confirm','new_confirm'):
            return [('yes',(450,265,620,315),'예','Yes',True),
                    ('no',(660,265,830,315),'아니요','No',True)]
        return [(name,(460,450-i*60,820,498-i*60),ko,en,enabled)
                for i,(name,ko,en,enabled) in enumerate((
                    ('resume','돌아가기','Resume',True),
                    ('new','새 게임','New game',True),
                    ('settings','설정 · 준비 중','Settings / Coming soon',False),
                    ('controls','조작 · 준비 중','Controls / Coming soon',False),
                    ('quit','게임 종료','Quit game',True)))]

    def update(self,inputs,new_game=None):
        if sdl2.SDLK_ESCAPE in inputs.pressed:
            if self.state is None:
                self.state='menu'
            else:
                self.back()
            inputs.held.clear()
            inputs.clicks.clear()
            return True
        if self.state is None:
            return False
        from reward_chest_ui import inside
        for point in inputs.clicks:
            for action,rect,_,_,enabled in self.buttons():
                if enabled and inside(point,rect):
                    if action=='resume':
                        self.state=None
                        inputs.held.clear()
                    elif action=='new' and new_game:
                        self.state='new_confirm'
                    elif action=='quit':
                        self.state='confirm'
                    elif action=='no':
                        self.state='menu'
                    elif action=='yes' and self.state=='new_confirm':
                        self.state=None
                        inputs.held.clear()
                        new_game()
                    elif action=='yes':
                        inputs.quit_requested=True
                    return True  # Consume the entire click batch across transitions.
        return True


def draw(hud,game):
    menu=game.pause
    if menu.state is None:
        return
    from pico2d import pico2d as p2d
    from equipment_ui import frame
    from reward_chest_ui import inside
    sdl2.SDL_SetRenderDrawBlendMode(p2d.renderer,sdl2.SDL_BLENDMODE_BLEND)
    p2d.draw_rectangle(0,0,1279,719,4,7,17,a=195,filled=True)
    frame((405,160,875,595))
    hud.text(640,550,'일시정지','Paused',centered=True,font=hud.title)
    p2d.draw_line(455,526,825,526,188,151,104)
    if menu.state=='confirm':
        hud.text(640,420,'정말로 종료할까요?','Really quit the game?',centered=True,font=hud.title)
    elif menu.state=='new_confirm':
        hud.text(640,420,'정말 새게임을 불러오시겠습니까?',
                 'Start a new game?',centered=True,font=hud.font)
    for _,rect,ko,en,enabled in menu.buttons():
        hover=enabled and inside(game.inputs.mouse,rect)
        color=(100,225,237) if hover else (188,151,104) if enabled else (76,80,96)
        frame(rect,color)
        hud.text(640 if menu.state=='menu' else (rect[0]+rect[2])/2,
                 (rect[1]+rect[3])/2,ko,en,centered=True,color=color)
    hud.text(640,183,'ESC 이전 화면','ESC Back',centered=True,font=hud.small,color=(188,151,104))
