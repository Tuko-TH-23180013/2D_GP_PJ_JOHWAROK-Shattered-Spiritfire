"""공통 UI 글꼴: 시스템 한글 고딕과 2배 래스터/선형 축소를 사용한다."""
from pathlib import Path
import os,struct
from functools import lru_cache
from sdl2 import sdlttf as ttf
from sprite_animation import ASSET_ROOT

RASTER_SCALE=2


@lru_cache(maxsize=1)
def font_source():
    fonts=Path(os.environ.get('WINDIR','C:/Windows'))/'Fonts'
    for name in ('NotoSansKR-Regular.ttf','NotoSansKR-VF.ttf','malgun.ttf'):
        path=fonts/name
        if path.is_file():return path,True
    return ASSET_ROOT/'font.ttf',False


@lru_cache(maxsize=4)
def regular_face(path):
    """Variable fonts can default to Thin. Select their named weight-400 face."""
    data=path.read_bytes()
    if len(data)<12:return 0
    for i in range(struct.unpack_from('>H',data,4)[0]):
        tag,_,offset,_=struct.unpack_from('>4sIII',data,12+16*i)
        if tag!=b'fvar':continue
        start,_,count,stride,instances,instance_size=struct.unpack_from('>HHHHHH',data,offset+4)
        axes=[struct.unpack_from('>4s',data,offset+start+j*stride)[0] for j in range(count)]
        if b'wght' not in axes:return 0
        weight=axes.index(b'wght')
        for j in range(instances):
            value=struct.unpack_from('>i',data,offset+start+count*stride+j*instance_size+4+weight*4)[0]
            if value==400*65536:return (j+1)<<16
    return 0


class UIFont:
    def __init__(self,size):
        path,_=font_source()
        self.raster_scale=RASTER_SCALE
        self.font=ttf.TTF_OpenFontIndex(str(path).encode('utf-8'),size*RASTER_SCALE,regular_face(path))
        if not self.font:raise RuntimeError('Could not load UI font: '+str(path))
        ttf.TTF_SetFontHinting(self.font,ttf.TTF_HINTING_LIGHT)
        ttf.TTF_SetFontKerning(self.font,1)

    def __del__(self):
        if getattr(self,'font',None):
            ttf.TTF_CloseFont(self.font)
            self.font=None
