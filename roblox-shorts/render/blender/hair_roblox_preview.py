import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "cast_preview.py")).read()
import cast, hair_roblox as HR, hair_ugc as HU
T = {k: v for k, v in __import__("villain_world").__dict__.items() if k == "_T"}["_T"]
cast.CAST["pm"] = dict(cast.CAST["vmilo"], cloth="#18162a", cloth2="#120f20", legs="#141220", glow="#a854ff", hair=("#0a080c", "#1d191f", "#4a424c")); cast.CAST["ps"] = dict(cast.CAST["skye"], hair=("#0e0d18", "#1f1e30", "#403f60"), cloth="#2f6fe0", cloth2="#2458c0"); cast.CAST["pd"] = dict(cast.CAST["dustin"], cloth="#ff7a2a", cloth2="#e0641a", hair=("#33211a", "#6a4a39", "#a98468"))
mk = cast.make; ST = dict(pm=("messy", "#a24cff"), ps=("layers", "#3fa0ff"), pd=("wavy", None))
if '--pick' in sys.argv: pk = sys.argv[sys.argv.index('--pick') + 1].split(','); ST = {f'x{i}': (b, dict(pm='#a24cff', ps='#3fa0ff', pd=None)[a]) for i, (a, b) in enumerate(q.split(':') for q in pk)}; cast.CAST.update({f'x{i}': dict(cast.CAST[q.split(':')[0]]) for i, q in enumerate(pk)})
def make(sc, w, *a, **k): r = mk(sc, w, *a, **k); (HU if ST[w][0] in ('messy', 'wavy', 'layers') else HR).apply(r, *ST[w]); return r
cast.make = make; sys.argv = [sys.argv[0], sys.argv[1], ",".join(ST)] + sys.argv[2:]; HEADS = "--heads" in sys.argv
if HEADS: src = src.replace("sc.render.filepath =", "c.ortho_scale = 2.53 * len(names); sc.render.resolution_y = int(w * 1.14 / len(names)); co.location.z = 5.0; co.rotation_euler = (V((0, 0, 4.8)) - co.location).to_track_quat('-Z', 'Y').to_euler(); [setattr(o, 'location', V((o.location.x * .5, o.location.y, o.location.z))) for o in bpy.data.objects if o.parent is None and o.type == 'EMPTY']; sc.render.filepath =").replace("sc.world.node_tree.nodes[\"Background\"].inputs[0].default_value = (.12, .13, .24, 1)", "sc.world.node_tree.nodes[\"Background\"].inputs[0].default_value = (.35, .5, .9, 1)")
exec(src)
