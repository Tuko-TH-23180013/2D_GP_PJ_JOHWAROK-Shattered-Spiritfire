"""Actual SDL draw timings; fixed-position fixture, not manual gameplay FPS."""
from pathlib import Path
import sys,time,statistics,cProfile,pstats
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from pico2d import pico2d as p2d
from main import MapGame

def main():
    p2d.open_canvas(1280,720,sync=False)
    game=MapGame()
    try:
        for name,x,y in [('far',600,100),('near',1740,280)]:
            game.player.x,game.player.y=x,y
            game.camera.follow(game.player)
            for _ in range(8):game.draw()
            samples=[]
            profiler=cProfile.Profile()
            profiler.enable()
            for _ in range(90):
                p2d.get_events()
                start=time.perf_counter()
                game.draw()
                samples.append((time.perf_counter()-start)*1000)
            profiler.disable()
            print(name,'median',round(statistics.median(samples),2),'p95',round(sorted(samples)[85],2),flush=True)
            pstats.Stats(profiler).sort_stats('cumtime').print_stats(9)
    finally:
        game.release_assets()
        p2d.close_canvas()

if __name__=='__main__':main()
