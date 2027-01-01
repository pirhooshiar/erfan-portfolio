"""In this town, when you get embarrassed, you disappear (1:39). World: gone_world.py; shots: gone1_shots.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gone_world, villain_world as VW
VW.WT = []; VW.film(os.path.join(os.path.dirname(os.path.abspath(__file__)), "gone1_shots.py"), END=99.405, out="out/gone1")
