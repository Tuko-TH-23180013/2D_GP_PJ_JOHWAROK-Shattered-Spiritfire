"""중간보스 등장 전용 시간축. 전투 상태·피해 판정을 생성하지 않는다."""
from dataclasses import dataclass
from pathlib import Path
import json
import math

ROOT=Path(__file__).resolve().parent/'Sprite_sheet/Monster/mid/hahoe_intro_v1'
FULL_SECONDS=10.0
RETRY_SECONDS=2.0
SKIP_HOLD_SECONDS=1.0
READY_SECONDS=.8
FOCUS_ZOOM=1.85


def smooth(value):
    t=max(0.,min(1.,value))
    return t*t*(3-2*t)


@dataclass
class Introduction:
    short:bool=False
    age:float=0.
    hold:float=0.
    finishing:bool=False
    ready_age:float=0.

    @property
    def duration(self):return RETRY_SECONDS if self.short else FULL_SECONDS

    @property
    def gust(self):
        age=self.age-(.15 if self.short else 8.35)
        return math.sin(age*13)*math.exp(-age*5)*.16 if 0<age<1 and not self.finishing else 0.

    @property
    def frame(self):
        if self.finishing:return 35
        if self.short:return min(35,30+int(self.age/RETRY_SECONDS*6))
        # 여섯 동작마다 고유한 중간 자세를 사용한다.
        for start,end,first,count in ((0,2,0,6),(2,4,6,6),(4,6,12,6),
                                      (6,8,18,6),(8,8.65,24,6),(8.65,10,30,6)):
            if self.age<end:return first+min(count-1,int(max(0,self.age-start)/(end-start)*count))
        return 35

    def update(self,dt,holding=False):
        dt=max(0.,dt)
        if self.finishing:
            self.ready_age+=dt
            return self.ready_age>=READY_SECONDS
        self.hold=self.hold+dt if holding else 0.
        self.age=min(self.duration,self.age+dt)
        if self.age>=self.duration or self.hold>=SKIP_HOLD_SECONDS:
            self.finishing=True
        return False

    def camera(self,game):
        camera=game.camera
        camera.zoom=game.stage.camera_zoom
        camera.follow(game.player)
        origin_x,origin_y=camera.x,camera.y
        if self.finishing:
            weight=1-smooth(self.ready_age/READY_SECONDS)
        else:
            weight=smooth(self.age/(.3 if self.short else 1.2))
        camera.zoom=game.stage.camera_zoom+(FOCUS_ZOOM-game.stage.camera_zoom)*weight
        target=max(0.,min(game.boss.x+game.boss.width/2-camera.visible_width/2,
                          game.stage.width-camera.visible_width))
        camera.x=origin_x+(target-origin_x)*weight
        camera.y=origin_y
        pulse=0 if self.short or self.finishing else max(0,1-abs(self.age-8.4)/.16)
        camera.shake=(math.sin(self.age*110)*3*pulse,math.cos(self.age*90)*2*pulse)


def draw_actor(visuals,game):
    from pico2d import pico2d as p
    scene=game.intro;boss=game.boss;camera=game.camera
    frames=visuals.hahoe_intro_atlas
    f=frames['frames'][scene.frame];l,t,w,h=f['cell']
    scale=132/frames['body_height']
    x=boss.x+boss.width/2
    # 원본 후반은 오른쪽을 보는 자세라 좌우를 뒤집어 플레이어 쪽을 향하게 한다.
    flip='h' if scene.frame>=15 else ''
    image=visuals.hahoe_intro_image
    # 혼기는 외곽에만 두며 탈·손·몸의 변화를 가리지 않는다.
    if not scene.short and 4<scene.age<8.7 and not scene.finishing:
        progress=min(1,(scene.age-4)/3)
        aura=visuals.hahoe_charge
        frame=int(scene.age*8)%8
        al,ar=round(frame%4*aura.w/4),round((frame%4+1)*aura.w/4)
        at,ab=round(frame//4*aura.h/2),round((frame//4+1)*aura.h/2)
        aura.opacify(min(1,(scene.age-4)/.4)*(.2+.25*progress))
        try:
            aura.clip_draw(al,aura.h-ab,ar-al,ab-at,*camera.screen_point(x,boss.y+80),
                           155*camera.zoom,180*camera.zoom)
        finally:aura.opacify(1)
    image.clip_composite_draw(l,image.h-t-h,w,h,0,flip,
        *camera.screen_point(x,boss.y+(f['foot']-h/2)*scale),w*scale*camera.zoom,h*scale*camera.zoom)
    # 짧은 검광. 등장 연출만 표시하며 Attack을 만들지 않는다.
    if not scene.short and 8.25<scene.age<8.5 and not scene.finishing:
        strength=math.sin((scene.age-8.25)/.25*math.pi)
        for n in range(3):
            a=camera.screen_point(x-20,boss.y+48+n*2)
            b=camera.screen_point(x-20-100*strength,boss.y+35+n*2)
            p.draw_line(*a,*b,180+n*25,205+n*15,240)


def draw_overlay(hud,game):
    from pico2d import pico2d as p
    import sdl2
    scene=game.intro
    fade=1-smooth(scene.ready_age/READY_SECONDS) if scene.finishing else smooth(scene.age/.4)
    sdl2.SDL_SetRenderDrawBlendMode(p.renderer,sdl2.SDL_BLENDMODE_BLEND)
    bar=round(64*fade)
    if bar:
        p.draw_rectangle(0,720-bar,1280,720,4,7,14,a=235,filled=True)
        p.draw_rectangle(0,0,1280,bar,4,7,14,a=235,filled=True)
    if not scene.short and 2.2<scene.age<4.2 and not scene.finishing:
        from Ui.HUD.dialogue import draw as draw_dialogue
        opacity=min(smooth((scene.age-2.2)/.2),smooth((4.2-scene.age)/.2))
        draw_dialogue(hud,'수호 무사','아직… 지켜야 한다.',speaker_en='Guardian',
                      line_en='I must... protect them.',opacity=opacity)
    if scene.short or scene.age>=8.65 or scene.finishing:
        hud.draw_boss(game)
        hud.text(640,535,'마지막 수호자','The Last Guardian',centered=True,font=hud.title)
    if not scene.finishing:
        hud.text(1100,30,'F 길게 · 건너뛰기','Hold F to skip',centered=True,font=hud.small)
        p.draw_rectangle(1010,14,1190,17,54,63,75,filled=True)
        p.draw_rectangle(1010,14,1010+180*min(1,scene.hold/SKIP_HOLD_SECONDS),17,159,201,218,filled=True)


class IntroAudio:
    """Own one mixer channel; pause/skip never alter other game audio channels."""
    def __init__(self):
        from pico2d import pico2d as p
        self.channel=-1;self.scene=None;self.sounds={}
        if getattr(p,'audio_on',False):
            self.sounds={name:p.load_wav(str(ROOT/(name+'.wav'))) for name in ('full','retry')}
            for sound in self.sounds.values():sound.set_volume(46)

    def sync(self,scene,paused=False):
        from sdl2 import sdlmixer as mix
        if scene is None or scene.finishing:
            self.stop();return
        if scene is not self.scene:
            self.stop();self.scene=scene
            sound=self.sounds.get('retry' if scene.short else 'full')
            if sound is not None:self.channel=mix.Mix_PlayChannel(-1,sound.wav,0)
        if self.channel>=0:
            (mix.Mix_Pause if paused else mix.Mix_Resume)(self.channel)

    def stop(self):
        if self.channel>=0:
            from sdl2 import sdlmixer as mix
            mix.Mix_HaltChannel(self.channel)
        self.channel=-1;self.scene=None
