"""Rebuild the hand-authored room trial; no procedural generation."""
import json
from pathlib import Path

path = Path(__file__).resolve().parents[1] / 'stages/02_pottery_steps.json'
data = json.loads(path.read_text(encoding='utf-8'))
data.update(name='Pottery workshop and watermill', height=900,
    exit_position=[2440,100],
    platforms=[[340,172,580,190,True],[560,262,800,280,True],
        [1300,172,1540,190,True],[1510,262,1770,280,True],
        [1950,262,2180,280,True],[1920,172,2110,190,True]],
    structures=[[0,460,900,900],[900,340,1200,900],
        [1200,500,2300,900],[2300,360,2600,900],
        [880,300,920,460],[1180,300,1220,500],[2280,300,2320,500]],
    encounters=[{'reward_x':0,'spawns':[
        ['onggi',460,190],['mask',660,280],['ember',740,302],
        ['onggi',520,100],['mask',750,100],['mask',430,100]]},
        {'reward_x':0,'spawns':[
        ['onggi',1350,190],['mask',1600,280],['ember',2040,302],
        ['onggi',1450,100],['mask',1770,100],['mask',2120,100]]}],
    route=[[100,100],[400,190],[650,280],[820,100],[1050,100],
        [1320,100],[1380,190],[1610,280],[1800,100],[1960,190],
        [2050,280],[2220,100],[2440,100]],
    layout_concept='Enclosed workshop, covered waterway, watermill hall and reward porch. Open doorways; trial dimensions.')
path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
