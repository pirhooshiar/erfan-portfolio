"""Ranked Villain, the hero story, Part 2. World: villain_world.py + hero_world.py + hero2_world.py; shots: hero2_shots.py, on the clock of the voice (135.42 s). The flashbacks are the real scenes of Part 1 (hero1_shots.py).
python hero2.py --out DIR [--shots a,b] [--fps 60] [--scale 1] [--samples 24] [--part k/n] [--chunk k/n] [--times 0.2,0.8] [--list]"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hero2_world, villain_world as VW
from hero2_words import WT
VW.WT = WT; H = os.path.dirname(os.path.abspath(__file__)); VW.PART1 = os.path.join(H, "hero1_shots.py")
VW.film(os.path.join(H, "hero2_shots.py"), END=135.4, out="out/hero2")
