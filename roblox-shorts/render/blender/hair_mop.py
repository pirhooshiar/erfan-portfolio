"""The boys' mop: hair_ugc's layered "messy" cut pulled close to the head, dark, with the fringe lifted above the eyes. mop(r, cols, tight=.45, brow=.44)."""
import cast, hair_ugc
DARK = ("#1a0a06", "#4c2012", "#96502c")  # dark reddish brown
def mop(r, cols=DARK, tight=.45, brow=.44, top=1.0):
    hair_ugc.apply(r, "messy", None, cols); me = r.hair.data; HC = cast.HC; n = len(me.vertices); co = [0.0] * n * 3; me.vertices.foreach_get("co", co); sm = lambda a, b, x: (lambda u: u * u * (3 - 2 * u))(min(1, max(0, (x - a) / (b - a))))
    for i in range(n):
        x, y, z = co[3 * i] - 0, co[3 * i + 1] - HC.y, co[3 * i + 2] - HC.z; k = ((abs(x) / .7) ** 4 + (abs(y) / .7) ** 4) ** .25  # how many head widths out, sideways
        if k > 1.12: f = (1.12 + (k - 1.12) * tight) / k; x *= f; y *= f
        fr = sm(-.30, -.55, y) if False else (1 - sm(-.62, -.40, y)); fr *= 1 - sm(.60, .74, abs(x))
        if z < brow: z = z + (brow + (z - brow) * .22 - z) * fr
        if z > .85: z = .85 + (z - .85) * top
        co[3 * i], co[3 * i + 1], co[3 * i + 2] = x, y + HC.y, z + HC.z
    me.vertices.foreach_set("co", co); me.update(); return r.hair
