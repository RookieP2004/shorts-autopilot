"""Rung 10: bloom and colour grade, per shot, measured then corrected.
Each shot gets a look (GRADE in films/<id>/grade.json): balance, contrast curve, split tone (shadow and highlight colour), one guarded accent,
halation, grain. A critic measures the graded frame and moves exposure, contrast and saturation until it sits inside the checklist limits; the same
correction is then used for the whole shot, so nothing flickers."""
import numpy as np, cv2
LOOKS={'clean':dict(sh=(1.06,1.0,.95),hi=(.96,1.0,1.05),sat=1.06,con=.20),'golden':dict(sh=(1.14,1.0,.90),hi=(.84,.98,1.10),sat=1.08,con=.24),'icy':dict(sh=(1.16,1.03,.90),hi=(1.05,1.01,.97),sat=.90,con=.22),'print':dict(sh=(.94,.97,1.06),hi=(.93,.99,1.03),sat=1.02,con=.20),
 'space':dict(sh=(1.20,.98,.92),hi=(.90,1.0,1.06),sat=1.05,con=.18),'pop':dict(sh=(1.05,.98,1.0),hi=(.94,1.0,1.04),sat=1.08,con=.16),'amber':dict(sh=(1.06,1.0,.98),hi=(.84,.98,1.09),sat=1.0,con=.24),'forest':dict(sh=(1.08,1.02,.92),hi=(.90,1.0,1.06),sat=1.34,con=.40)}        # BGR multipliers
W,H=1080,1920; Y,X=np.mgrid[0:H,0:W].astype('f'); VIG=(1-.11*np.clip(((X/W-.5)**2*1.5+(Y/H-.48)**2)*2.1,0,1))[...,None]; _r=np.random.default_rng(5); GR=[(cv2.GaussianBlur(_r.normal(0,1,(H,W)).astype('f'),(0,0),.9)*1.5)[...,None] for _ in range(8)]
lum=lambda a:(a@np.array([.0722,.7152,.2126],'f'))[...,None]
def apply(a,L,ex=1,con=0,sat=1,f=0,grain=.010,glow=.35,ray=None):
    a=a*ex; y=lum(a); t=np.clip(y,0,1); sh=np.array(L['sh'],'f'); hi=np.array(L['hi'],'f'); w=(1-t)**2.2; v=t**1.6; a=a*(1+(sh-1)*.55*w)*(1+(hi-1)*.42*v)
    c=L['con']+con; y=lum(a); y2=np.clip(y,0,1.4); s=y2+(c)*y2*(y2-.42)*(1.15-y2)*1.9; a=a*(s/np.maximum(y,1e-4)); y=lum(a); sp=np.abs(a-y).max(-1,keepdims=True); a=y+(a-y)*(L['sat']*sat*1.07)*(1-.30*np.clip(sp*1.7-.55,0,1))          # vivid things are held back, dull things lifted
    q=cv2.resize(a,(W//4,H//4)); b=np.clip(q-.74,0,1); b=cv2.GaussianBlur(b,(0,0),7)*.55+cv2.GaussianBlur(b,(0,0),26)*.75; b=cv2.resize(b,(W,H))*np.array([.82,.95,1.15],'f'); a=a+b*glow                                                # halation: light bleeds warm
    if ray is not None: a=a+ray
    a=np.where(a>.90,.90+(1-np.exp(-(a-.90)/.10))*.095,a); a=a*VIG; y=lum(a); a=a+GR[f%8]*grain*(1.25-.75*np.clip(y,0,1)); return np.clip(a+.006,0,1)
def measure(a):
    s=cv2.resize(a,(270,480)); y=lum(s)[...,0]; mx=s.max(-1); mn=s.min(-1); st=(mx-mn)/(mx+1e-4); return dict(mean=float(y.mean()),hi=float((y>.965).mean()),lo=float((y<.02).mean()),con=float(np.percentile(y,95)-np.percentile(y,5)),sat=float(st[y>.05].mean()) if (y>.05).any() else 0)
def solve(frames,L,target=(.34,.64),dark=False):
    """the critic: up to 8 rounds of measure and correct"""
    ex,con,sat=1.0,0.0,1.0; log=[]
    for i in range(8):
        m=[measure(apply(a,L,ex,con,sat)) for a in frames]; g={k:float(np.mean([x[k] for x in m])) for k in m[0]}; log.append((round(ex,2),round(con,2),round(sat,2),{k:round(v,3) for k,v in g.items()})); ok=True; lo,hi=(.07,.30) if dark else target
        if g['hi']>.02: ex*=.95; ok=False
        elif g['mean']<lo: ex*=min(1.18,1+(lo-g['mean'])*1.6); ok=False
        elif g['mean']>hi: ex*=max(.88,1-(g['mean']-hi)*1.2); ok=False
        if g['con']<(.35 if dark else .46): con+=.10; ok=False
        if g['sat']>.58: sat*=.93; ok=False
        elif g['sat']<.20 and sat<1.2: sat*=1.08; ok=False
        if ok: break
    return dict(ex=ex,con=min(con,.6),sat=sat),log
