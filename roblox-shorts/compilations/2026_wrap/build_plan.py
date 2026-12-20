# Builds plan.json for pipeline/countdown.py from the picks (2026 Wrap).
import json,sys
V='/home/user/wrap_src/vo/'
CAM={'10_mukbang.mp4':[0,0,445,445],'09_animal_hospital.mp4':[0,0,520,500],'07_shawarma.mp4':[0,0,470,425]}
SP=[
 (10,'MUKBANG GAME','@Foltyn','10_mukbang.mp4',[('00:35.0','00:50.7'),('01:04.9','01:15.5'),('03:36.3','03:51.0'),('04:18.8','04:26.4'),('08:01.8','08:13.7'),('11:03.6','11:20.0'),('13:51.2','13:56.2'),('14:05.4','14:13.8'),('12:35.3','12:59.6')]),
 (9,'ANIMAL HOSPITAL','@Foltyn','09_animal_hospital.mp4',[('03:37.3','03:58.9'),('05:50.9','06:00.4'),('12:51.7','13:25.7'),('16:28.0','16:41.8'),('19:29.1','19:44.1'),('20:27.4','20:39.8'),('21:47.8','22:01.6'),('30:07.9','30:24.9'),('31:17.2','31:39.8')]),
 (8,'BUILD A BOAT','@BlockSoup','08_build_a_boat.mp4',[('00:25.8','00:58.6'),('01:26.0','01:49.2'),('02:09.0','02:28.8'),('02:35.5','02:47.4'),('04:18.7','04:31.5'),('04:35.3','05:05.6'),('06:54.0','07:18.6'),('07:46.0','08:14.6'),('12:49.0','13:16.0'),('10:14.5','10:34.6')]),
 (7,'SCARY SHAWARMA','@Foltyn','07_shawarma.mp4',[('02:43.5','03:04.2'),('06:24.5','06:34.0'),('07:31.7','07:42.6'),('08:37.0','08:56.0'),('11:35.9','12:02.2'),('12:41.5','12:58.6'),('10:46.4','10:59.7')]),
 'stay1',
 (6,'RAINBOW FRIENDS','@Folix','06_rainbow_friends.mp4',[('04:44.6','04:56.8'),('04:56.8','05:11.5'),('07:18.6','07:44.0'),('13:43.4','14:00.3'),('16:28.2','16:39.5'),('21:15.9','21:26.0'),('23:56.0','24:19.0'),('28:05.0','28:28.5'),('31:10.0','31:26.0'),('16:14.2','16:22.6')]),
 (5,'99 NIGHTS IN THE FOREST','@Folix','05_99_nights.mp4',[('00:23.1','00:51.5'),('02:15.2','02:40.0'),('04:38.4','05:00.3'),('05:48.0','06:26.8'),('07:59.8','08:14.7'),('08:19.1','08:43.0'),('09:26.1','09:57.1'),('11:22.6','11:38.6'),('03:36.4','04:03.0')]),
 'stay2',
 (4,'KNOCKOUT','@Quimic','04_knockout.mp4',[('00:30.7','00:44.0'),('01:40.0','01:54.8'),('02:17.0','02:48.5'),('03:08.8','03:16.5'),('04:30.0','04:54.0'),('06:20.6','06:40.0'),('06:40.0','06:53.0'),('07:00.5','07:13.6'),('07:24.0','07:54.3'),('08:13.8','08:26.0'),('05:29.0','05:54.0')]),
 (3,'A DESERT TRIP','@Folix','03_desert_trip.mp4',[('01:13.5','01:42.5'),('02:22.0','02:41.0'),('02:50.0','03:06.0'),('04:50.0','05:13.0'),('05:44.0','05:59.5'),('07:45.5','07:51.0'),('08:10.0','08:38.5'),('09:03.0','09:23.0')]),
 'stay3',
 (2,'KICK BALL TO SPACE','@Foltyn','02_kick_ball.mp4',[]),
 (1,'INK GAME','@GibbsonTV','01_ink_game.mp4',[('00:46.6','00:50.4'),('00:53.0','01:13.9'),('01:36.0','02:07.3'),('03:17.5','03:32.9'),('03:56.5','03:58.7'),('04:07.0','04:09.3'),('04:55.0','05:08.9'),('08:03.0','08:08.9'),('08:17.5','08:38.8'),('09:21.5','09:54.5'),('09:57.5','10:03.4'),('11:00.3','11:15.4'),('11:41.5','11:45.0')]),
]
HOLD={('06_rainbow_friends.mp4','04:56.8'):[[5.48,6.72]],('09_animal_hospital.mp4','03:37.3'):[[11.6,13.4]],('09_animal_hospital.mp4','05:50.9'):[[5.6,9.5]]}
BIGCAM={('02_kick_ball.mp4','00:47.5'),('02_kick_ball.mp4','27:32.6')}
# source audio drops out here: fill with our music bed (bed_at keeps the track continuous)
FILL={('01_ink_game.mp4','09:21.5'):{'fill':[20.8,33.0],'bed_at':30},('01_ink_game.mp4','09:57.5'):{'mute':[[0,99]],'bed_at':42.2},('01_ink_game.mp4','11:00.3'):{'fill':[1.5,15.1],'bed_at':48.1}}
MUTE_ALL={('01_ink_game.mp4','00:46.6'),('01_ink_game.mp4','03:56.5'),('01_ink_game.mp4','04:04.3'),('01_ink_game.mp4','04:07.0')}
import os
def ts(t): a,b=t.split(':'); return float(a)*60+float(b)
kb=json.load(open('picks/kick_ball.json')) if os.path.exists('picks/kick_ball.json') else None
seg=[{'type':'video','path':'/home/user/wrap_src/intro_main.mp4'}]; n=0
for s in SP:
  if isinstance(s,str): seg.append({'type':'bumper','src':'01_ink_game.mp4','at':'09:30.0','vo':V+s+'.wav'}); continue
  r,t,c,src,clips=s
  if r==2:
    if not kb: continue
    clips=[(x['start'],x['end']) for x in kb['clips']]; CAM[src]=kb['cam_box']
  seg.append({'type':'card','rank':r,'title':t,'credit':c,'vo':V+f'{r}_card.wav'})
  FX=json.load(open('picks/qc_fixes.json'))
  ex=[]
  for a,b in clips:
    f=FX.get(f'{src}|{a}')
    if f=='drop': continue
    if not f: ex.append((a,b,None)); continue
    for j,(pa,pb) in enumerate(f['parts']):
      hh=[[h0-(ts(pa)-ts(a)),h1-(ts(pa)-ts(a))] for h0,h1 in f['hold'] if ts(a)+h0>=ts(pa) and ts(a)+h1<=ts(pb)]
      ex.append((pa,pb,hh or None))
  for i,(a,b,qh) in enumerate(ex):
    d={'type':'clip','src':src,'start':a,'end':b,'credit':c}
    if qh: d['hold']=qh
    if src in CAM: d['cover']=CAM[src]
    n+=1
    if n%3==0 and i<len(clips)-1 and r!=1: d['pill']=True
    if (src,a) in BIGCAM: d['cover']=[0,0,610,570]
    if (src,a) in HOLD: d['hold']=HOLD[(src,a)]+d.get('hold',[])
    if (src,a) in MUTE_ALL: d['mute']=[[0,99]]
    if (src,a) in FILL: d.update(FILL[(src,a)])
    seg.append(d)
  if os.path.exists(V+f'{r}_react.wav'): seg.append({'type':'react','vo':V+f'{r}_react.wav'})
json.dump({'out':'/home/user/wrap_src/wrap_2026.mp4','work':'/home/user/wrap_src/build','src_dir':'/home/user/wrap_src','bed':'/home/user/erfan-portfolio/roblox-shorts/assets/music/private/numbers.mp3','segments':seg},open('plan.json','w'),indent=1)
print(len(seg),'segments')
