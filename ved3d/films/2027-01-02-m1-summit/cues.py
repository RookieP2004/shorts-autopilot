"""Sound cues from the contact frames in shots.py -> jobs/<id>/assets/shot_sNN.mp4.cues.json"""
import json
F=lambda f:round(f/30,3)
# second mix, 2027-01-02, learned from the toast film: hits about 6 dB stronger, nothing that hums or hisses lies under the words
C={0:[(0,'wind',.16)],1:[(F(18),'chime',.8)],2:[(0,'wind',.14),(F(39),'pop',.95),(F(64),'swoosh_soft',1.5)],3:[(F(16),'whoosh',1.3),(F(42),'pop',1.3)],4:[(F(38),'tape',1.1)],5:[(F(9),'thud',.9)],6:[(F(2),'chime',.6)],7:[(F(20),'sizzle',.30),(F(44),'stomp',1.0),(F(68),'stomp',1.0)],
 8:[(F(23),'thud',1.4),(F(51),'thud',1.4),(F(81),'thud',1.4)],9:[(F(14),'latch',.95),(F(50),'ding',.85)],10:[(F(14),'bubbles',.25)],11:[(F(t),'tick',1.3) for t in (10,38,66)]+[(F(82),'hit',.9)],12:[(0,'wind',.10)],13:[(F(51),'latch',1.3)]}
for k,v in C.items(): json.dump({'cues':[dict(t=t,sfx=s,gain=g) for t,s,g in v]},open(f'jobs/2027-01-02-m1/assets/shot_s{k:02d}.mp4.cues.json','w'))
