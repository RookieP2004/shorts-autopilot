"""Sound cues from the contact frames in shots.py -> jobs/<id>/assets/shot_sNN.mp4.cues.json"""
import json
F=lambda f:round(f/30,3)
C={0:[(0,'wind',.35)],1:[(F(18),'chime',.55)],2:[(0,'wind',.45),(F(39),'pop',.5),(F(64),'swoosh_soft',.9)],3:[(F(16),'whoosh',.8),(F(42),'pop',.7)],4:[(F(38),'tape',.6)],5:[(F(9),'tick',.5)],6:[(F(2),'chime',.4)],7:[(F(20),'sizzle',.8),(F(44),'stomp',.6),(F(68),'stomp',.6)],
 8:[(F(23),'thud',.7),(F(51),'thud',.7),(F(81),'thud',.7)],9:[(F(14),'latch',.7),(F(50),'ding',.8)],10:[(F(14),'bubbles',.6)],11:[(F(t),'tick',.7) for t in (10,38,66)]+[(F(82),'hit',.45)],12:[(0,'wind',.4)],13:[(F(51),'latch',.9)]}
for k,v in C.items(): json.dump({'cues':[dict(t=t,sfx=s,gain=g) for t,s,g in v]},open(f'jobs/2027-01-02-m1/assets/shot_s{k:02d}.mp4.cues.json','w'))
