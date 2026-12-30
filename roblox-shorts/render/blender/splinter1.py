"""The Splinter, Part 1. World: villain_world.py + splinter_world.py; shots: splinter1_shots.py."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import splinter_world, villain_world as VW
VW.WT = []; VW.film(os.path.join(os.path.dirname(os.path.abspath(__file__)), "splinter1_shots.py"), END=15.0, out="out/splinter1")
