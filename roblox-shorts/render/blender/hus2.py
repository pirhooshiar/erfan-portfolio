"""Huss, video 2: locked in, found, and a giant hand takes him. World: hus_world.py; shots: hus2_shots.py. The tear itself and the police lights are added in assemble_hus.py."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hus_world, villain_world as VW
VW.WT = []; VW.film(os.path.join(os.path.dirname(os.path.abspath(__file__)), "hus2_shots.py"), END=23.6, out="out/hus2")
