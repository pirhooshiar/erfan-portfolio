"""The Listener (the scary story). World: villain_world.py + listener_world.py; shots: listener1_shots.py, on the clock of the voice (134.0 s).
python listener1.py --out DIR [--shots a,b] [--fps 60] [--scale 1] [--samples 24] [--part k/n] [--chunk k/n] [--times 0.2,0.8] [--list] [--dry]"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import listener_world, villain_world as VW
from listener1_words import WT
VW.WT = WT; VW.LW = listener_world
VW.film(os.path.join(os.path.dirname(os.path.abspath(__file__)), "listener1_shots.py"), END=134.0, out="out/listener1")
