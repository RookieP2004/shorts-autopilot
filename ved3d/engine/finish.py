"""Finish a shot: film finish of its styles, the in-picture style wipe, upscale if needed, one clip per line.
blender's python is not needed: python3 finish.py <film dir> <frames dir> <out dir> <shot list|all> [wipes.json]   wipes: {"1":[start,length,x,y]}"""
import sys,os,json,subprocess
import numpy as np, cv2
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import grade3d as G
FD,IN,OUT,WH=sys.argv[1:5]; WP=json.load(open(sys.argv[5])) if len(sys.argv)>5 else {}; PL={r['k']:r for r in json.load(open(FD+'/plan.json'))}; TI=json.load(open(FD+'/timing.json'))['scenes']; W,H=1080,1920; os.makedirs(OUT,exist_ok=True)
Y,X=np.mgrid[0:H,0:W].astype('f'); vig=1-.16*np.clip(((X/W-.5)**2*1.6+(Y/H-.5)**2)*2.2,0,1)[...,None]; rg=np.random.default_rng(3); GR=[cv2.GaussianBlur(rg.normal(0,1,(H,W)).astype('f'),(0,0),.8)[...,None] for _ in range(6)]
nz=cv2.resize(rg.normal(0,1,(20,12)).astype('f'),(W,H),interpolation=cv2.INTER_CUBIC)
def post(a,p,f):
    if 'sepia' in p: g=a@np.array([.11,.59,.30],'f'); a=.55*a+.45*np.stack([g*.72,g*.88,g*1.04],-1)
    if 'tilt' in p: b=cv2.GaussianBlur(a,(0,0),9); m=np.clip(np.abs(Y/H-.52)*3.2-.55,0,1)[...,None]; a=a*(1-m)+b*m
    if 'split' in p: a=a.copy(); a[:,3:,2]=a[:,:-3,2]; a[:,:-3,0]=a[:,3:,0]
    if 'vhs' in p: a=a*(.96+.04*np.sin(Y*1.6)[...,None])
    return np.clip(a,0,1)
def rd(p): a=cv2.imread(p); a=a if a.shape[0]==H else cv2.resize(a,(W,H),interpolation=cv2.INTER_LANCZOS4); return a.astype('f')/255
pp=lambda k:[q for r in('cast','world','finish') if r in PL[k] for q in PL[k][r]['post']]
GC=json.load(open(FD+'/grade.json')) if os.path.exists(FD+'/grade.json') else {}; SOL={}
def sol(k,pre=''):
    key=(k,pre)
    if key not in SOL:
        c=GC.get(str(k if not pre else k-1),{}); L=G.LOOKS[c.get('look','clean')]; n=TI[k]['frames'] if not pre else 30; fs=[rd(f'{IN}/s{k:02d}{pre}_{int(n*u):03d}.jpg') for u in(.1,.5,.9)]; r,lg=G.solve(fs,L,tuple(c.get('mean',(.34,.64))),c.get('dark',False)); SOL[key]=(L,r,c.get('glow',.35)); print('GRADE',k,pre,c.get('look'),lg[0],'->',lg[-1],flush=True)
    return SOL[key]
_x=np.arange(0,1.0001,1/1023,'f'); _c=.5+(_x-.5)*1.06; HOME=np.stack([_c+.12*((sh-.5)*2*(1-_c)**2*.6+(hi-.5)*2*_c**2*.5) for sh,hi in((.322,.420),(.290,.702),(.114,1.0))],-1)   # the special home look: the toast film's own grade, BGR
def gr(a,k,pre,f,p):
    if PL[k].get('special')=='home' and not pre: q=(np.clip(a,0,1)*1023).astype('i4'); return np.clip(np.stack([HOME[q[...,c],c] for c in range(3)],-1),0,1)
    return gr_(a,k,pre,f,p)
def gr_(a,k,pre,f,p): L,r,g=sol(k,pre); return G.apply(a,L,f=f,glow=g*(1.7 if 'bloom' in p or 'flare' in p else 1),grain=.020 if 'grain' in p else .011,**r)
for k in (range(len(TI)) if WH=='all' else map(int,WH.split(','))):
    n=TI[k]['frames']; o=os.path.join(OUT,f'shot_s{k:02d}.mp4'); e=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-crf','12','-preset','fast','-pix_fmt','yuv420p',o],stdin=subprocess.PIPE); w=WP.get(str(k))
    for f in range(n):
        a=gr(post(rd(f'{IN}/s{k:02d}_{f:03d}.jpg'),pp(k),f),k,'',f,pp(k))
        if w and f<w[0]+w[1]:
            b=gr(post(rd(f'{IN}/s{k:02d}p_{f:03d}.jpg'),pp(k-1),f),k,'p',f,pp(k-1)); u=(f-w[0])/w[1]
            if u<=0: a=b
            else:
                d=np.hypot((X-w[2]*W)/W,(Y-w[3]*H)/W)+.045*nz; r=(u*u*(3-2*u))*2.1; m=np.clip((r-d)/.02,0,1)[...,None]; ed=np.exp(-((r-d)/.035)**2)[...,None]; a=np.clip(a*m+b*(1-m)+ed*.45,0,1)
        e.stdin.write((a*255+.5).astype('u1').tobytes())
    e.stdin.close(); e.wait(); print('CLIP',k,n,flush=True)
