"""Original synthetic cues. Standard-library PCM generation; no external recording."""
from pathlib import Path
import math,random,struct,wave

ROOT=Path(__file__).resolve().parents[1]/'Sprite_sheet/Monster/mid/hahoe_intro_v1'
RATE=22050

def build(name,duration):
    rng=random.Random(127);data=bytearray();wind=0.
    for i in range(round(duration*RATE)):
        t=i/RATE;noise=rng.uniform(-1,1);wind=wind*.97+noise*.03
        fade=min(1,t/.15,(duration-t)/.3)
        value=.10*wind
        # 낮은 문 울림, 탈 부착/뒤틀림의 긴장음, 마지막 검명.
        cues=((0.,70,.8),(4.,145,.6),(6.,95,1.7),(8.35,1300,.65)) if name=='full' else ((.15,1300,.65),)
        for start,freq,length in cues:
            age=t-start
            if 0<=age<length:
                envelope=math.exp(-age*6/length)*min(1,age/.015)
                value+=envelope*(.18*math.sin(2*math.pi*freq*age)+.06*math.sin(2*math.pi*freq*1.413*age)+.08*noise)
        if name=='full' and 4<t<8.3:
            value+=.035*math.sin(t*2*math.pi*(54+2*math.sin(t*3)))*min(1,(t-4)/2)
        data.extend(struct.pack('<h',round(max(-1,min(1,value*fade))*32767)))
    with wave.open(str(ROOT/(name+'.wav')),'wb') as out:
        out.setnchannels(1);out.setsampwidth(2);out.setframerate(RATE);out.writeframes(data)

if __name__=='__main__':
    build('full',10);build('retry',2)
