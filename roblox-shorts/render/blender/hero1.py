"""Ranked Villain, the hero story, Episode 1. World: villain_world.py + hero_world.py; shots: hero1_shots.py, written straight on the clock of the voice (121.9 s). dark_milo.py (EP=hero) makes the rooftop: 0 to 4.20, 6.34 to 7.94 and 118.44 to the end.
python hero1.py --out DIR [--shots a,b] [--fps 60] [--scale 1] [--samples 24] [--part k/n] [--chunk k/n] [--times 0.2,0.8] [--list]"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hero_world, villain_world as VW
VW.film(os.path.join(os.path.dirname(os.path.abspath(__file__)), "hero1_shots.py"), END=118.44, out="out/hero1")
