"""One Day Off, beep version. World: villain_world.py + quit_world.py; shots: quit2_shots.py, on the clock of the voice (126.6 s).
python quit1.py --out DIR [--shots a,b] [--fps 60] [--scale 1] [--samples 24] [--part k/n] [--chunk k/n] [--times 0.2,0.8] [--list] [--dry]"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import quit_world, villain_world as VW
from quit2_words import WT
VW.WT = WT; VW.S = quit_world.S
VW.film(os.path.join(os.path.dirname(os.path.abspath(__file__)), "quit2_shots.py"), END=126.6, out="out/quit2")
