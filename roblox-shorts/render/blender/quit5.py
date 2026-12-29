"""One Day Off, the new opening shot (quit5_shots.py)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import quit_world, villain_world as VW
WT = [(0.02, .12), (.14, .28), (.34, .64)]  # "when they're ten"
VW.VWF = VW.__file__; VW.WT = WT; VW.S = quit_world.S
VW.film(os.path.join(os.path.dirname(os.path.abspath(__file__)), "quit5_shots.py"), END=0.7667, out="out/quit5")
