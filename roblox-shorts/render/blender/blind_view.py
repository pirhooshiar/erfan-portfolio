"""stills of the blind story: python blind_view.py SHOTS_FILE --out DIR ..."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import blind_world, villain_world as VW
f = sys.argv.pop(1); VW.WT = []; VW.film(f, END=float(os.environ.get("END", 2)), out="out/blind")
