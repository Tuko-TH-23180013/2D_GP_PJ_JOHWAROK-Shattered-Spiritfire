"""Reproduce the authored demo layouts. Run explicitly; not used at game startup."""
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]/'stages'

def save(file, width, start, exit, platforms, route, kinds, placements, concept):
    p=ROOT/file
    d=json.loads(p.read_text(encoding='utf-8'))
    spawns=[[kinds[i%len(kinds)],x,y+22 if kinds[i%len(kinds)] in ('ember','sotdae') else y]
            for i,(x,y) in enumerate(placements)]
    half=len(spawns)//2
    d.update(width=width,height=1200,start_position=start,exit_position=exit,
             platforms=[[x,y-18,r,y,True] for x,r,y in platforms],route=route,
             layout_concept=concept,
             encounters=[dict(reward_x=0,spawns=spawns[:half]),dict(reward_x=0,spawns=spawns[half:])])
    p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

def main():
    # Roofs alternate with ground courtyards; a low exit after the final drop.
    save('01_village_roofs.json',2800,[100,100],[2630,100],
         [(260,600,190),(600,980,280),(1020,1320,190),
          (1540,1840,190),(1840,2220,280),(2250,2520,190)],
         [[100,100],[350,190],[720,280],[1120,190],[1420,100],
          [1630,190],[1970,280],[2340,190],[2640,100]],
         ['jangseung','mask','sotdae'],
         [(330,190),(480,190),(710,280),(890,280),(1110,190),(1280,100),
          (1450,100),(1610,190),(1770,190),(1950,280),(2290,190),(2530,100)],
         'Broken roof bridges and ground courtyards; descend to the village gate.')
    # Clockwise rim and a return to a central exit; upper rim is not the goal.
    save('02_pottery_steps.json',2600,[100,100],[1310,280],
         [(250,530,190),(420,740,280),(280,620,460),(600,940,550),
          (1000,1380,550),(1440,1820,550),(1880,2240,460),
          (2110,2450,280),(1780,2100,190),(1020,1480,280),
          (1460,1760,190)],
         [[100,100],[330,190],[500,280],[380,460],[700,550],[1110,550],
          [1540,550],[1980,460],[2220,280],[1880,190],[1570,190],[1320,280]],
         ['onggi','mask','sotdae'],
         [(320,190),(500,280),(360,460),(690,550),(1090,550),(1510,550),
          (1980,460),(2200,280),(1870,190),(1540,190),(1090,280),(1320,100)],
         'Pottery courtyard loop: cross the rim, descend the far side, return to the centre.')
    # High entrance, broad descending galleries, ground exit. Left ladder is recovery only.
    save('05_granary_lofts.json',2800,[180,640],[2620,100],
         [(100,600,640),(620,1100,460),(1160,1640,280),(1700,2240,190),
          (180,470,190),(420,710,280),(180,470,370),(420,710,460),(180,470,550)],
         [[180,640],[430,640],[750,460],[980,460],[1280,280],[1510,280],
          [1830,190],[2110,190],[2630,100]],
         ['rice_chest','mask','ember'],
         [(280,640),(470,640),(710,460),(930,460),(1220,280),(1480,280),(1770,190),
          (2050,190),(2360,100),(2570,100),(230,190),(500,280),(240,370),(250,550)],
         'Collapsed granary: enter in the loft and drop through galleries; left recovery ladder.')
    # Centre hub with two unequal branches, rejoin at the hub portal.
    save('06_forest_canopy.json',2800,[1360,280],[1410,280],
         [(1160,1600,280),(1000,1300,190),(1600,1900,190),
          (800,1130,370),(450,790,460),(180,500,370),
          (1510,1740,370),(1680,2000,460),(2040,2390,550),(2400,2740,370),
          (2100,2410,190),(440,770,190)],
         [[1360,280],[900,370],[550,460],[280,370],[550,190],[1080,190],
          [1360,280],[1570,370],[1780,460],[2160,550],[2520,370],[2200,190],
          [1740,190],[1420,280]],
         ['jige','jangseung','mask','sotdae'],
         [(860,370),(520,460),(230,370),(490,190),(750,100),(1040,190),(1240,280),
          (1740,460),(2110,550),(2460,370),(2160,190),(1690,190),(1920,100),(2600,100)],
         'Twin grove hub: explore low west and high east branches, return to the central shrine.')

def overview():
    from html import escape
    parts=['<svg xmlns="http://www.w3.org/2000/svg" width="1000" height="1140" viewBox="0 0 1000 1140">',
           '<rect width="1000" height="1140" fill="#101827"/>',
           '<g font-family="sans-serif" fill="#e8dfce">',
           '<text x="30" y="30" font-size="20">JOHWAROK / platform layout studies</text>',
           '<text x="30" y="55" font-size="13">Green: entrance / Cyan: portal / Red: enemies / Dotted: example traversal</text>']
    for i,f in enumerate(('01_village_roofs.json','02_pottery_steps.json','05_granary_lofts.json','06_forest_canopy.json')):
        d=json.loads((ROOT/f).read_text(encoding='utf-8'))
        ox,oy,sx,sy=40,300+i*270,920/d['width'],.18
        def pt(x,y):return ox+x*sx,oy-y*sy
        parts.append(f'<text x="40" y="{oy-210}" font-size="15">{escape(d["layout_concept"])}</text>')
        for l,b,r,t,_ in [[0,0,d['width'],100,False],*d['platforms']]:
            x,y=pt(l,t)
            parts.append(f'<rect x="{x}" y="{y}" width="{(r-l)*sx}" height="{max(3,(t-b)*sy)}" fill="#718b9b"/>')
        points=' '.join(f'{x:.1f},{y:.1f}' for x,y in (pt(x,y+20) for x,y in d['route']))
        parts.append(f'<polyline points="{points}" fill="none" stroke="#b6a57b" stroke-width="1" stroke-dasharray="4 5"/>')
        for z in d['encounters']:
            for _,x,y in z['spawns']:
                x,y=pt(x,y+25)
                parts.append(f'<rect x="{x}" y="{y}" width="5" height="5" fill="#ed6d79"/>')
        for label,color,xy in [('IN','#b4df80',d['start_position']),('OUT','#67e4df',d['exit_position'])]:
            x,y=pt(*xy)
            parts.append(f'<circle cx="{x}" cy="{y-7}" r="7" fill="{color}"/><text x="{x-12}" y="{y-21}" font-size="11">{label}</text>')
    parts.append('</g></svg>')
    (ROOT.parent/'docs'/'stage_layouts.svg').write_text('\n'.join(parts),encoding='utf-8')

if __name__=='__main__':
    main()
    overview()
