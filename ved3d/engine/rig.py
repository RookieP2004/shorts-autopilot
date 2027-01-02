from mathutils import Euler, Quaternion
V3=Vector; UP=Vector((0,0,1))
def ez(k,e): return {'s':k*k*(3-2*k),'o':1-(1-k)**3,'i':k**3,'l':k,'h':0}[e]
def tr(keys,f):
    Z=lambda v: Vector(v) if isinstance(v,(tuple,list)) else v
    if f<=keys[0][0]: return Z(keys[0][1])
    for a,b in zip(keys,keys[1:]):
        if f<=b[0]:
            k=ez((f-a[0])/max(1e-6,b[0]-a[0]),b[2] if len(b)>2 else 's'); return Z(a[1])+(Z(b[1])-Z(a[1]))*k
    return Z(keys[-1][1])
def spring(t,hz,z,fps=30):
    x=t[0]*1; v=x*0; out=[]; w=2*pi*hz; n=10; h=1/fps/n
    for g in t:
        for _ in range(n): v=v+((g-x)*w*w-v*2*z*w)*h; x=x+v*h
        out.append(x*1)
    return out
wob=lambda f,s,a=1: a*noise.noise(Vector((f*s,a*7.3+s*3,s*31)))
def key(o,f,*ps):
    for p in ps: o.keyframe_insert(p,frame=f)
def setpts(n,pts,f):
    for p,c in zip(O[n].data.splines[0].points,pts): p.co=(*c,1); p.keyframe_insert('co',frame=f)
def setq(o,q,f):
    if q.dot(o.rotation_quaternion)<0: q=-q
    o.rotation_quaternion=q; key(o,f,'rotation_quaternion')
def ik(a,b,l1,l2,pole):
    d=b-a; L=min(d.length,(l1+l2)*.999); L=max(L,abs(l1-l2)+.02); u=d.normalized(); p=(pole-u*pole.dot(u)); p=p.normalized() if p.length>1e-5 else Vector((0,0,1))
    k=(l1*l1-l2*l2+L*L)/(2*L); h=sqrt(max(0,l1*l1-k*k)); return a+u*k+p*h,a+u*L
CUR={'relax':(.35,.35,.42,.50,.58),'open':(.0,.06,.04,.06,.10),'spread':(-.35,-.05,-.08,-.05,0),'point':(.9,.02,1.45,1.55,1.6),'fist':(1.0,1.5,1.55,1.55,1.5),'grip':(.8,.95,1.0,1.05,1.1),'hold':(.35,.45,.5,.55,.6),'flat':(.15,.10,.10,.10,.12)}
VIS={'None':(0,1,0),'m1':(.22,1,.0),'talk':(.62,1.05,0),'m3':(.85,1,0),'oo':(.48,.58,1),'ee':(.34,1.25,0)}
U1,U2,T1,T2=.285,.265,.388,.388
CH={}; MZ=-.137
def use(n):
    """make one cast member the active one: pose() and act() move it"""
    global O,tree,MY,fy
    O,tree,MY=CH[n]['O'],CH[n]['tree'],CH[n]['MY']
    def fy(x,z):
        h=tree.ray_cast(Vector((x,-1,z)),Vector((0,1,0))); return h[0].y if h[0] else -.15
def pose(p,f):
    """p: one frame of Ved; everything in world space except chest/head turns."""
    h=O['hips']; h.location=p['hip']; h.rotation_euler=p['hipr']; sq=p.get('sq',1); w=sq**-.5; h.scale=(w,w,sq); key(h,f,'location','rotation_euler','scale')
    c=O['chest']; c.rotation_euler=p['ch']; key(c,f,'rotation_euler')
    Mh=Matrix.LocRotScale(h.location,Euler(p['hipr']),Vector((w,w,sq))); Mc=Mh@Euler(p['ch']).to_matrix().to_4x4()
    hd=O['head']; hd.rotation_euler=p['hd']; key(hd,f,'rotation_euler'); Mn=Mc@Matrix.LocRotScale(hd.location,Euler(p['hd']),None)
    setpts('neck',(Mc@V3((0,.015,.53)),Mc@V3((0,.008,.62)),Mn@V3((0,-.005,.09))),f)
    Rc=Mc.to_3x3().normalized()
    for s,n in ((-1,'L'),(1,'R')):
        sh=Mc@V3((s*.222,.010,.480)); wr,pn,fd,cu,pole=p['h'+n]; e,wr=ik(sh,wr,U1,U2,pole); u1=(e-sh).normalized(); u2=(wr-e).normalized()
        ce=e+u2*.085; setpts('slv'+n,(sh,sh+u1*.12,e+(-u2+u1)*.012,e+u2*.03,ce),f); setpts('fa'+n,(e+u2*.03,e+u2*.15,wr+u2*.012),f)
        cf=O['cuf'+n]; cf.location=ce; key(cf,f,'location'); setq(cf,u2.to_track_quat('Z','Y'),f)
        d=fd.normalized() if fd is not None else u2; d=(d*.75+u2*.25).normalized() if fd is not None else d; y=(pn-d*pn.dot(d)); y=y.normalized() if y.length>1e-4 else Vector((0,1,0)); z=-d; x=y.cross(z)
        ha=O['hand'+n]; ha.location=wr; key(ha,f,'location'); setq(ha,Matrix((x,y,z)).transposed().to_quaternion(),f)
        for i in range(4):
            j=i if s<0 else 3-i; v=cu[4-i] if s>0 else cu[4-i]
            idx=(4-i) if s<0 else (1+i)          # index finger sits on the thumb side
            idx=(1+i) if s<0 else (4-i)
            v=cu[idx]; a=O[f'f{n}{i}a']; a.rotation_euler=(v*.95,(i-1.5)*-.07*(1-min(1,abs(v))),0); O[f'f{n}{i}b'].rotation_euler=(v*1.05,0,0); key(a,f,'rotation_euler'); key(O[f'f{n}{i}b'],f,'rotation_euler')
        t=cu[0]; ta=O['t'+n+'a']; ta.rotation_euler=(.25+t*.75,-s*-(.95-.75*max(0,t)),0); O['t'+n+'b'].rotation_euler=(t*.5,s*(.15+.2*t),0); key(ta,f,'rotation_euler'); key(O['t'+n+'b'],f,'rotation_euler')
        ft,fyaw,fpit=p['f'+n]; fq=Euler((fpit,0,fyaw)).to_quaternion(); ak=ft+fq@V3((0,.018,.085)); hj=Mh@V3((s*.088,.012,-.055)); kn,ak2=ik(hj,ak,T1,T2,Euler((0,0,p['hipr'][2]*.5+fyaw*.5)).to_matrix()@V3((s*.06,-1,0)))
        setpts('leg'+n,(hj,hj+(kn-hj)*.5,kn,kn+(ak-kn)*.5,ak),f); fo=O['foot'+n]; fo.location=ft; key(fo,f,'location'); setq(fo,fq,f)
        # eye
        lk=O['look'+n]; lx,lz=p['look']; lk.rotation_euler=(-lz,0,lx); key(lk,f,'rotation_euler'); u,l=p['lid'+n]; br=p['br'+n]
        O['up'+n].rotation_euler=(-.66+u*1.16-lz*.35*(1-u),s*-.10+p.get('tilt',0)*-s*.3*(1-u),0); O['lo'+n].rotation_euler=(.80-l*.62,0,0); key(O['up'+n],f,'rotation_euler'); key(O['lo'+n],f,'rotation_euler')
        pts=[]
        for k,(bx,bz) in enumerate(((.026,.078),(.062,.094),(.108,.092),(.148,.064))):
            z_=bz+br[min(k,2)]*(1 if k<3 else .6); pts.append((s*bx,fy(s*bx,z_)-.008,z_))
        setpts('brow'+n,pts,f)
    o_,w_,sm=p['mouth']; j=o_; 
    for n in ('skin','beard'): kb=O[n].data.shape_keys.key_blocks['jaw']; kb.value=j; kb.keyframe_insert('value',frame=f)
    W=.047*w_*(1+.22*max(0,sm)); gap=.040*j
    def my(x,z): return fy(x,max(-.16,z))
    up=[];dn=[]
    sk_=p.get('skew',0)
    for i in range(7):
        k=i/3-1; x=k*W; cz=MZ+.030*sm*(abs(k)**1.7)+sk_*k*.010; b=(1-abs(k)**2.2); up.append((x,my(x,cz)-.003,cz+.003*b+.002)); dn.append((x,my(x,cz)-.004+.003*j*b,cz-.005*b-gap*b))
    setpts('lipU',up,f); setpts('lipD',dn,f)
    cv=O['cav']; cv.scale=(max(.02,W*.90/.05*min(1,j*6+.02)),.17*min(1,j*6)+.02,max(.02,gap*.62/.05)); cv.location=(0,MY+.006,MZ-gap*.5); key(cv,f,'scale','location')
    t=O['ton']; t.scale=(max(.01,w_*min(1,j*2.2)),.35*min(1,j*4)+.01,.45*j+.01); t.location=(0,MY-.003,MZ-gap*.86); key(t,f,'scale','location'); tt=O['teeth']; q=min(1,max(0,(j-.12)*4)); tt.scale=(max(.01,w_*q),max(.01,q),max(.01,q)); tt.location=(0,MY-.0055,MZ-.004-.004*q); key(tt,f,'scale','location')
    for s,n in ((-1,'L'),(1,'R')):
        q=.012*max(-.5,sm); pts=[(s*.004,my(0,-.105)-.008,-.106),(s*.026,my(.026,-.108)-.010,-.106+q*.2),(s*.050,my(.05,-.117)-.008,-.116+q*.5+s*sk_*.006),(s*.068*(.6+.4*w_),my(.066,-.134)-.007,-.132+q+s*sk_*.010),(s*.076*(.6+.4*w_),my(.074,-.15)-.004,-.152+q*.6)]
        setpts('mus'+n,pts,f)
NEUT=dict(brL=(0,0,0),brR=(0,0,0),lidL=(.18,.1),lidR=(.18,.1),look=(0,0),mouth=(0,1,.15),tilt=0)
FACE={'calm':((0,0,0),(0,0,0),.20,.10,.15),'deadpan':((-.006,-.006,-.004),(-.006,-.006,-.004),.50,.22,-.10),'angry':((-.022,-.010,.006),(-.022,-.010,.006),.30,.30,-.5),'shock':((.026,.032,.026),(.026,.032,.026),0,0,-.1),
 'worry':((.026,.010,-.006),(.026,.010,-.006),.10,.10,-.6),'sly':((-.012,-.006,.004),(.010,.022,.020),.40,.32,.5),'happy':((.016,.024,.016),(.016,.024,.016),.14,.60,2.1),'warm':((.012,.010,.002),(.012,.010,.002),.22,.40,1.25),'suspect':((-.018,-.008,.002),(.008,.020,.018),.42,.36,-.15),'squeeze':((-.016,-.010,-.006),(-.016,-.010,-.006),1,.9,-.7)}
def faces(keys,n0,n1):
    """keys: [(frame, face)]; the brows lead and overshoot, lids snap"""
    F=range(n0,n1); g=lambda fn:[tr([(a,fn(FACE[b]),'o') for a,b in keys_(keys)],f) for f in F]
    bl=spring(g(lambda q:Vector(q[0])),5,.5); br=spring(g(lambda q:Vector(q[1])),5,.5); u=spring(g(lambda q:q[2]),8,.8); l=spring(g(lambda q:q[3]),8,.8); s=spring(g(lambda q:q[4]),5,.6)
    return bl,br,u,l,s
def keys_(k):
    out=[(k[0][0],k[0][1])]
    for (a,x),(b,y) in zip(k,k[1:]): out+=[(b,x),(b+4,y)]
    return out
