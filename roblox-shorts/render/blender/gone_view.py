"""Look at characters without a set: gone_view.py OUT.jpg who:face:turn[:armL:armR[:wear[:van mode:k]]],... [--w 420] [--close]"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gone_world as GW, sold_world, sold_space, sold_real, sold_new, villain_world as VW
s = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "zalien_view.py")).read().replace("import sold_world, sold_space, sold_real, sold_new, zalien, ", "import ")
s = s.replace("q = [float(x) for x in a[3:]] + [0] * 3", "q = [float(x) for x in a[3:5]] + [0] * 3; wr = a[5] if len(a) > 5 else ''").replace("r.face(k); f =", "r.face(k); [setattr(o, 'hide_render', n != wr) for n, O in r.opt.items() for o in O]; VW.R[who] = r; GW.whole(); len(a) > 7 and GW.van(who, float(a[7]), a[6]); f =")
s = s.replace('cast.make(sc, who, ("neutral",))', 'cast.make(sc, who, ("neutral",) + tuple({b[1] for b in L if b[0] == who}))')
exec(compile(s, "view", "exec"))
