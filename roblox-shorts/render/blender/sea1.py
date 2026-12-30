"""Our ocean story: look test. World: sea_world.py; shots: sea1_shots.py."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sea_world, villain_world as VW
VW.WT = []; VW.film(os.path.join(os.path.dirname(os.path.abspath(__file__)), "sea1_shots.py"), END=12.0, out="out/sea1")
