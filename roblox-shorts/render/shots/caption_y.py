"""Put captions below faces: python3 shots/caption_y.py  (writes captions.y_at from shot names)."""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
Y = {
 'role': {.82: 'ra03 ra05 ra06 ra07 rb03 rc02 rh03 ri01 ri03 ri04 rj01 rj02 rk04 rk05 rn02 rp02 rq05 rr01 ru01 rv02 '
               'rw01 rw02 rx01 rx02 rx03 ry03 rA01 rA02 rB01 rD03 rE02 rE03 rF01 rF02 rv01', .86: 'rD01 rC02 rG02'},
 'giants': {.82: 'tc01 tc02 tc03 tf01 tk03 tk04 tl01 tl03 tq03 tr01 ts01 tz02 ub01 ub02 ub04',
            .88: 'ti02 tm03 tm05', .47: 'ta01', .5: 'ub05 uc01'},
}
for ep, rules in Y.items():
    p = f'{H}/edit_{ep}.json'
    e = json.load(open(p))
    want = {k: y for y, names in rules.items() for k in names.split()}
    t, out, seen = 0.0, [], set()
    for s in e['shots']:
        k = s['file'].split('_')[0]
        if k in want:
            seen.add(k)
            out.append([round(t, 2), round(t + s['dur'], 2), want[k]])
        t += s['dur']
    assert seen == set(want), set(want) - seen
    e['captions']['y_at'] = out
    json.dump(e, open(p, 'w'), indent=1, ensure_ascii=False)
