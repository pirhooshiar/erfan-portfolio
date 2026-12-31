"""In This World, Every Time I Save Someone, I Turn Into the Ocean (Part 1). World: villain_world.py + sea_world.py; shots: sea1_shots.py, on the clock of the voice (84.8 s).
python sea1.py --out DIR [--shots a,b] [--fps 60] [--scale 1] [--samples 24] [--part k/n] [--chunk k/n] [--times 0.2,0.8] [--list]"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sea_world, villain_world as VW
VW.CALM = float(os.environ.get("CALM", ".6"))  # livelier than the calm default (.35): the owner likes how the reference moves
VW.WT = []; VW.film(os.path.join(os.path.dirname(os.path.abspath(__file__)), "sea1_shots.py"), END=84.80, out="out/sea1")
