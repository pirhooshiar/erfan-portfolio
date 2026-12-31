"""Huss, video 1: he tears the picture open. World: hus_world.py; shots: hus1_shots.py. The tear itself and the police lights are added in assemble_hus.py."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hus_world, villain_world as VW
VW.WT = []; VW.film(os.path.join(os.path.dirname(os.path.abspath(__file__)), "hus1_shots.py"), END=25.14, out="out/hus1")
