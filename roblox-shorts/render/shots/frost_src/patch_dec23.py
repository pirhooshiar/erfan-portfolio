"""Dec 23 fixes on top of make_frost.py's output (run after it): readable hook, dark-blue ice dome, two-eye close-up."""
import json, os
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'frost')
def load(n): return json.load(open(f'{D}/{n}.json'))
def save(n, j): json.dump(j, open(f'{D}/{n}.json', 'w'))
def cam(t, p, g, f, **k): return dict(t=t, pos=list(p), target=list(g), fov=f, roll=0, **k)
HK = [-4.0, 6.75, -13.4]                      # the Frost Man's whole face fills the window
C0 = ((-3.5, 6.9, 0.2), (-4.0, 6.75, -10.0), 40)
WIN = dict(pos=[-4.0, 7.0, -9.6], color='#8fd0ff', intensity=16, dist=12)
def window(j, k=1.0):
    for l in j['lights']:
        if l['pos'] == [-4.0, 7.0, -12.5]: l['intensity'] = 20 * k
j = load('wa01_hook'); window(j); j['lights'].append(WIN)
fh = next(p for p in j['props'] if p['id'] == 'fh'); fh.update(pos=HK, size=0.4, keys=[
    dict(t=0, pos=[-4.0, 6.2, -14.6], rot=[6, -10, 0]), dict(t=0.45, pos=HK, rot=[0, 6, 0]), dict(t=1.6, pos=[-4.0, 6.75, -13.1], rot=[0, 8, 4])])
j['camera']['keys'] = [cam(0, *C0), cam(1.6, (-3.85, 6.9, -2.2), (-4.0, 6.85, -10.0), 40, ease='inOutSine')]
j['camera']['shake'] = [dict(t=0.42, amp=0.25, dur=0.4)]
j['bursts'][0].update(pos=[-4.0, 6.7, -8.3], size=0.06, n=18, color='#8fc8f0'); save('wa01_hook', j)
j = load('wa02_hears'); [p.update(pos=HK, size=0.4) for p in j['props'] if p['id'] == 'fh']; save('wa02_hears', j)
for n in ('wf02_coldest', 'wg02_crunch', 'wq01_footsteps', 'wq02_tell'):
    j = load(n); window(j)
    if n == 'wg02_crunch': j['props'] = [p for p in j['props'] if p['asset'] != 'frost/frost_rim']   # camera is outside: shards would hide his face
    save(n, j)
j = load('wq03_rule'); window(j); j['lights'].append(WIN)
for p in j['props']:
    if p['asset'] == 'frost/frost_head':
        p.update(size=0.4, pos=[HK[0], -80.0, HK[2]], keys=[dict(t=0, pos=[HK[0], -80.0, HK[2]], rot=[6, -10, 0]),
                 dict(t=0.838, pos=[-4.0, 6.2, -14.6], rot=[6, -10, 0], cut=True)])
k = j['camera']['keys']; j['camera']['keys'] = [k[0], cam(k[1]['t'], *C0, ease='inOutSine'), cam(k[2]['t'], *C0)]; save('wq03_rule', j)
# he crouches down over them: camera low behind the kids, his whole face coming down
j = load('wl02_bent')
j['props'] = [p for p in j['props'] if p['asset'] != 'frost/frost_man'] + [dict(id='fm', asset='frost/frost_man', pos=[1.4, -29.76, 226.0], rot=[-4, 180, 0],
    keys=[dict(t=0, pos=[1.4, -33.0, 226.0], rot=[-4, 180, 0]), dict(t=1.0, pos=[1.4, -52.0, 225.0], rot=[-14, 180, 0]), dict(t=1.36, pos=[1.4, -53.0, 225.0], rot=[-14, 180, 0])])]
j['lights'].append(dict(pos=[1.4, -20.0, 206.0], color='#9fe4ff', intensity=40, dist=26))
j['camera'] = dict(keys=[cam(0, (4.6, -27.0, 193.0), (1.6, -8.0, 214.0), 62), cam(1.0, (4.2, -27.0, 194.2), (1.6, -20.0, 214.0), 62, ease='inOutSine'), cam(1.36, (4.2, -27.0, 194.2), (1.6, -20.0, 214.0), 62)],
                   handheld=0.8, bokeh=0, shake=[dict(t=0.6, amp=0.3, dur=0.5)]); save('wl02_bent', j)
j = load('wl04_eyes'); j['camera']['keys'] = [cam(0, (2.2, -25.4, 190.5), (1.4, -24.7, 209.0), 46), cam(1.72, (1.7, -25.2, 194.2), (1.4, -24.7, 209.0), 46, ease='inOutSine')]; save('wl04_eyes', j)
# inside the dome: a warm key on the faces, both boys whole in frame
KEY = dict(pos=[3.4, -25.4, 207.6], color='#ffe0b8', intensity=20, dist=12)
for n in ('wm01_frozen', 'wm02_notcold', 'wm07_think', 'wm03_inside', 'wm05_warm'):
    j = load(n)
    if n not in ('wm03_inside', 'wm05_warm'):
        for l in j['lights']:
            if l['pos'][1] == -25.56: l['intensity'] = 5
    else:
        j['lights'].append(KEY)
        for a in j['actors']:
            if a['id'] == 'kai': a['pos'][0] = 1.7
            if a['id'] == 'theo': a['pos'][0] = 3.7
        T = j['duration']; j['camera']['keys'] = [cam(0, (2.9, -26.6, 209.3), (2.8, -27.1, 203.4), 64), cam(T, (2.88, -26.6, 208.9), (2.8, -27.1, 203.4), 64, ease='inOutSine')]
    save(n, j)
j = load('wn03_everyone')
for l in j['lights']:
    if l.get('accent'): l['intensity'] = 20
    if l['pos'][:1] == [10.0]: l['intensity'] = 6
save('wn03_everyone', j)
