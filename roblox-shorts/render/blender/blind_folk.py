"""The people of the blind town: everybody their own person, with their own thing to do; the things they carry"""
import blind_town as TN, joints as J, cast, sold_world as SW, villain_world as VW, film as F, gone_world as GW, hair_mop, hair_ugc, real_sets as RS, sold_real as SR, blind_world as BW
from blind_world import X, E, box, cyl, blob, mesh, picture, lathe, tube, rad, C, SN, PI, sol
from PIL import Image, ImageDraw
P_ = SW.P_; jk = dict(kind="jacket")
cast.CAST.update(tbiz=P_("#e6bd9f", **jk, cloth="#33435e", tee="#f4f1ea", trim="#b8323a", ink="#b8323a", legs="#2b374e", shoe="#1f1a18"),
 tgran=P_("#f0cdb4", **jk, cloth="#b8688a", tee="#f6efe2", trim="#f6efe2", ink="#f6efe2", legs="#6a5a78", shoe="#4a3a44"),
 tjog=P_("#8a5a3e", kind="hoodie", cloth="#18a8b8", word="RUN", num="7", trim="#0c5a66", ink="#f2fbff", wsize=330, legs="#20242e", shoe="#ff7a2c"),
 tbak=P_("#eac4a8", **jk, cloth="#f2eee4", tee="#f2eee4", trim="#c8a468", ink="#c8a468", legs="#8a6a4c", shoe="#3a2c24"),
 tkid=P_("#f2d0b6", kind="hoodie", cloth="#ffb51f", word="ZAP", num="1", trim="#9a5a08", ink="#3a2408", wsize=330, legs="#3c5a8c", shoe="#e8402c"))
VW.SCALE.update(tbiz=1.07, tgran=.95, tjog=1.02, tbak=1.05, tkid=.76)
SW.HAIR.update(tbiz=(("#140c08", "#3a241a", "#6a4632"), "crop"), tgran=(("#8a8890", "#c4c2ca", "#f0eef4"), "crop"), tjog=(("#060507", "#1a151a", "#40363e"), "spikes"), tbak=(("#3a1c0a", "#9a5222", "#d88a48"), "shag"), tkid=(("#3a200c", "#9a6428", "#e0aa5c"), "shag"))
_d = VW.dress
def dress(r):
    _d(r)
    if r.who == "tgran":
        m = cast.mat("tgbun", "#c4c2ca", rough=.85); HP = (0, 0, 4.97); cast.hang(VW._sphere((0, .34, 5.66), (.46, .42, .38), m, 24), r.hairp, HP); g = cast.mat("tgl", "#d8a83a", rough=.3, metal=.7)
        r.objs += [o for o in r.hairp.children if o not in r.objs]
    if r.who == "tkid": hair_mop.mop(r, SW.HAIR["tkid"][0], tight=.35)
VW.dress = dress
def prop(n): F.CUR[0] = n; return E(n, (0, 0, -80))
def props():
    pp = sol("hpaper", "#c89a62", .85, var=.1); wd = sol("hwood", "#b98850", .6, var=.15); bl = sol("hblk", "#2a211c", .35, var=.1); gd = sol("bcgold", "#e0a93a", .25, metal=.9, var=.03); r_ = lambda *a: [rad(q) for q in a]
    P = prop("h_bag"); box((0, 0, -.2), (.95, .62, 1.25), pp, bevel=.03, parent=P); [cyl((x, y, .2), (x * 1.5, y, 1.35), .10, .09, sol("hbread", "#d8963e", .6, var=.2), 12, P) for x, y in ((-.2, .05), (.12, -.1))]; SR.leaves("hleek", [(.28, .12, .62, .24)], 160, P, 2, .14, ("#2f7a2a", "#5cb040", "#a8dc6a")); [blob((x, -.12, .46), .15, sol("hap", "#e0302a", .25, var=.08), 1, P, 0, 3) for x in (-.02, .3)]
    P = prop("h_case"); box((0, 0, -.62), (.34, 1.5, 1.0), sol("hcase", "#7a4422", .35, var=.12), bevel=.07, parent=P); [box((0, y, -.5), (.37, .10, 1.02), bl, bevel=.02, parent=P) for y in (-.45, .45)]; tube([(0, -.25, -.12), (0, -.2, .06), (0, .2, .06), (0, .25, -.12)], .045, bl, P)
    P = prop("h_news"); im = Image.new("RGB", (900, 620), "#efeadc"); d = ImageDraw.Draw(im)
    for q in (0, 450): d.text((q + 225, 52), "THE DAILY TOWN", font=BW.fit("DMSerif", "THE DAILY TOWN", 400, 60), anchor="mm", fill="#22201c") if False else d.rectangle((q + 24, 26, q + 426, 74), fill="#2a2824"); d.rectangle((q + 24, 96, q + 230, 260), fill="#8a9aa4"); [d.rectangle((q + (250 if y < 270 else 24), y, q + 426 - (y * 7 % 50), y + 7), fill="#77736a") for y in range(100, 590, 18)]
    for s in (-1, 1): (lambda o: setattr(o, "rotation_euler", (rad(-14), 0, rad(s * 13))))(picture("hnews%d" % s, im.crop((0, 0, 450, 620) if s < 0 else (450, 0, 900, 620)), .92, 1.25, P, (s * .45, .0, 0), .12))
    P = prop("h_cup"); lathe([(0, -.3), (.14, -.3), (.19, .22), (.20, .22), (.20, .30), (.12, .34), (0, .34)], sol("hcup", "#f6f1e6", .4, var=.03), 24, P); lathe([(.16, -.16), (.185, .08), (.19, .08), (.165, -.16)], sol("hslv", "#a86a3a", .8, var=.1), 24, P)
    P = prop("h_ball"); blob((0, 0, 3.4), (.72, .72, .86), sol("hball", "#f0303a", .12, var=.02), 1, P, 0, 4); tube([(0, 0, 2.5), (.05, 0, 1.6), (-.04, 0, .8), (0, 0, 0)], .018, bl, P)
    P = prop("h_mail"); box((0, 0, 0), (.9, .04, .6), sol("henv", "#f8f4e8", .7, var=.03), bevel=.01, parent=P); mesh([(-.44, -.024, .29), (.44, -.024, .29), (0, -.024, -.02)], [(0, 2, 1)], sol("henv2", "#dcd4c0", .7, var=.03), parent=P)
    P = prop("h_broom"); cyl((0, 0, 1.2), (0, 0, -3.0), .06, .06, wd, 12, P); [cyl((x, 0, -2.9), (x * 2.2, .02, -3.9), .07, .09, sol("hbr", "#d8b04a", .9, var=.25), 8, P) for x in (-.3, -.2, -.1, 0, .1, .2, .3)]; box((0, 0, -2.95), (.72, .2, .22), sol("hred", "#c8322a", .5, var=.05), bevel=.05, parent=P)
    P = prop("h_ham"); cyl((0, .1, 0), (0, -1.1, 0), .07, .06, wd, 12, P); box((0, -1.15, .05), (.26, .28, .72), sol("hst", "#8a9098", .3, metal=.8, var=.1), bevel=.05, parent=P)
    P = prop("h_rope"); [tube([(.42 * C(a) * k, .09 * (j - 1.5), .42 * SN(a) * k) for a in [q * PI / 10 for q in range(21)]], .07, sol("bcrope", "#f0cf86", .9, var=.1), P) for j, k in enumerate((.94, 1, 1, .94))]
    P = prop("h_line"); X["h_lines"] = tube([(0, k / 12, -.28 * SN(PI * k / 12)) for k in range(13)], .065, sol("bcrope", "#f0cf86", .9, var=.1), P)
    F.CUR[0] = None
_b = VW.build_props
def bp_(): _b(); props()
VW.build_props = bp_
