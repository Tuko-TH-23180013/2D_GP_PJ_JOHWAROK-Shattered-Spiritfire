"""탈놀이 회랑/신수목 제단의 명시적 데모 배치 재생성. 실행 시 두 JSON을 갱신한다."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]/'stages'


def save(name,title,platforms,route,spawns,exit,concept):
    path=ROOT/name
    data=json.loads(path.read_text(encoding='utf-8'))
    data.update(name=title,width=2200,height=1000,start_position=[100,100],exit_position=exit,
                platforms=[[l,y-18,r,y,True] for l,r,y in platforms],route=route,
                layout_concept=concept,
                encounters=[{'reward_x':0,'spawns':spawns[:6]},{'reward_x':0,'spawns':spawns[6:]}])
    path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')


def main():
    save('08_market_courtyard.json','Abandoned mask theatre',
         [(240,500,190),(440,720,280),(180,580,460),(600,950,550),
          (1250,1600,550),(1620,2020,460),(1480,1760,280),(1700,1960,190),
          (900,1300,460),(920,1280,280)],
         [[100,100],[300,190],[500,280],[350,460],[670,550],[900,550],
          [1080,460],[1320,550],[1500,550],[1780,460],[1600,280],[1850,190],
          [1500,100],[1120,280]],
         [['mask',500,280],['mask',350,460],['ember',680,572],['onggi',850,100],
          ['jangseung',1020,460],['mask',1150,280],['mask',1340,550],
          ['ember',1770,482],['onggi',1570,280],['mask',1830,190],
          ['jangseung',1420,100],['mask',1960,100]],
         [1100,280],'Two side galleries surround a low central stage; loop down to central reward portal.')
    save('09_shrine_approach.json','Sacred tree root altar',
         [(300,640,190),(600,900,280),(340,700,460),(1560,1900,190),
          (1300,1600,280),(1500,1860,460)],
         [[100,100],[380,190],[700,280],[500,460],[820,280],[1100,100],
          [1450,280],[1660,460],[1740,190],[1120,100]],
         [['jangseung',480,190],['ember',420,482],['jige',740,280],
          ['mask',1040,100],['onggi',820,100],['mask',650,100],
          ['jangseung',1360,280],['ember',1620,482],['jige',1740,190],
          ['mask',1450,100],['rice_chest',1930,100],['mask',1250,100]],
         [1100,100],'Broad low ritual basin beneath colossal trunk; two short root shoulders, central ground portal.')


if __name__=='__main__':main()
