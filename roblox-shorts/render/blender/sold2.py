"""My friend sold the Earth for a sandwich: the long version (2:42). World: sold1 + sold_new.py; shots: sold2_shots.py (it borrows the shots of sold1_shots.py that still fit). The last 2.7 seconds are flashes of the film, made in the edit."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sold_world, sold_space, sold_real, sold_new, zalien, villain_world as VW
VW.WT = []; VW.film(os.path.join(os.path.dirname(os.path.abspath(__file__)), "sold2_shots.py"), END=159.7, out="out/sold2")
