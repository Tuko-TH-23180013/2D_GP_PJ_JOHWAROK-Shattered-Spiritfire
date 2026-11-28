"""Hand-authored 4+4 trial route; re-running preserves identical layouts."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]/'stages'

def save(file,data):
    (ROOT/file).write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

def room(name,theme,width,platforms,route,spawns,structures):
    return dict(name=name,category='normal',art_theme=theme,width=width,height=1000,
        start_position=route[0],exit_position=route[-1],route=route,
        platforms=[[l,t-18,r,t,True] for l,r,t in platforms],structures=structures,
        encounters=[dict(reward_x=0,spawns=spawns[:len(spawns)//2]),
                    dict(reward_x=0,spawns=spawns[len(spawns)//2:])],
        layout_concept='Authored enclosed-to-open transition; trial layout, no combat locks.')

def main():
    save('10_pottery_workshop.json',room('Onggi workshop','workshop',1600,
        [(340,580,190),(560,800,280),(1100,1380,190),(1300,1510,280)],
        [[100,100],[400,190],[650,280],[850,100],[1160,190],[1350,280],[1460,100]],
        [['onggi',450,190],['mask',660,280],['onggi',550,100],['mask',760,100],
         ['onggi',1140,190],['ember',1350,302],['mask',1070,100],['mask',1320,100]],
        [[0,460,920,1000],[920,360,1060,1000],[1060,500,1600,1000],
         [900,300,940,460],[1040,300,1080,500]]))
    save('11_ruined_cloister.json',room('Ruined ritual cloister','cloister',3000,
        [(300,600,190),(550,850,280),(1250,1480,190),(1460,1700,280),
         (1740,2030,460),(2050,2310,280),(2420,2690,190)],
        [[100,100],[400,190],[650,280],[1000,100],[1300,190],[1550,280],
         [1800,460],[2110,280],[2500,190],[2800,100]],
        [['mask',440,190],['jige',680,280],['rice_chest',580,100],
         ['mask',930,100],['onggi',1300,190],['ember',1550,302],
         ['jangseung',1810,460],['ember',2130,302],['mask',2490,190],
         ['jige',1730,100],['rice_chest',2340,100],['mask',2650,100]],
        [[0,480,1050,1000],[1050,650,1800,1000],[2500,650,3000,1000],
         [1020,300,1060,650]]))
    path=ROOT/'06_forest_canopy.json'
    d=json.loads(path.read_text(encoding='utf-8'))
    ratio=3200/d['width']
    for p in d['platforms']: p[0],p[2]=round(p[0]*ratio),round(p[2]*ratio)
    for p in d['route']: p[0]=round(p[0]*ratio)
    for key in ('start_position','exit_position'):d[key][0]=round(d[key][0]*ratio)
    for z in d['encounters']:
        for s in z['spawns']:s[1]=round(s[1]*ratio)
    d['width']=3200
    if [2210,460] not in d['route']:
        d['route'].insert(next(i for i,p in enumerate(d['route']) if p[1]==550),[2210,460])
    save(path.name,d)
    save('09_shrine_approach.json',room('Sacred tree root altar','shrine',3400,
        [(300,640,190),(600,900,280),(340,700,460),
         (2560,2900,190),(2300,2600,280),(2500,2860,460)],
        [[100,100],[380,190],[700,280],[500,460],[820,280],[1100,100],
         [2200,100],[2450,280],[2660,460],[2740,190],[1700,100]],
        [['jangseung',480,190],['ember',420,482],['jige',740,280],
         ['mask',1440,100],['onggi',1000,100],['mask',650,100],
         ['jangseung',2360,280],['ember',2620,482],['jige',2740,190],
         ['mask',2050,100],['rice_chest',2930,100],['mask',1750,100]],[]))

if __name__=='__main__':main()
