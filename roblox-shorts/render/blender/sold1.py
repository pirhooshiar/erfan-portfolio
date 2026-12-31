"""Mikey sold the Earth. World: villain_world.py + sold_world.py; shots: sold1_shots.py."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sold_world, villain_world as VW
VW.WT = []; VW.film(os.path.join(os.path.dirname(os.path.abspath(__file__)), "sold1_shots.py"), END = 8.2, out="out/sold1")
