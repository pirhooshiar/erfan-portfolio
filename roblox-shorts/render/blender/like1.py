"""The most liked Roblox video of 2027 (0:31). World: like_world.py; shots: like1_shots.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import like_world, villain_world as VW
VW.WT = []; VW.film(os.path.join(os.path.dirname(os.path.abspath(__file__)), "like1_shots.py"), END=31.415, out="out/like1")
