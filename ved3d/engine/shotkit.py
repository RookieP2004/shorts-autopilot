"""Shot helpers shared by every 3D film: put / show / act / walk / cam / light_rig. One shot is built and rendered at a time."""
import json,os
GAP=30; PRE=14; WHO='ved'; SEED={}
ss=lambda a,b,x:(lambda k:k*k*(3-2*k))(max(0,min(1,(x-a)/(b-a))))
Q=lambda *e: Euler(e).to_quaternion()
def clock(path):
    global TI,BASE; TI=json.load(open(path))['scenes']; BASE=[40]*len(TI)
def rng(k): return range(-PRE,TI[k]['frames']+5)
def put(e,f,loc=None,q=None,sc=None):
    if loc is not None: e.location=loc; e.keyframe_insert('location',frame=f)
    if q is not None:
        if e.rotation_mode=='QUATERNION':
            if q.dot(e.rotation_quaternion)<0: q=-q
            e.rotation_quaternion=q; e.keyframe_insert('rotation_quaternion',frame=f)
        else: e.rotation_euler=q; e.keyframe_insert('rotation_euler',frame=f)
    if sc is not None: e.scale=(sc,)*3 if not isinstance(sc,(tuple,list,Vector)) else sc; e.keyframe_insert('scale',frame=f)
GONE=V3((0,0,-9)); USED={}
def show(e,k,fn):
    """fn(f) -> (loc,quat,scale) or None when it is off stage"""
    B=BASE[k]; r=list(rng(k)); e.rotation_mode='QUATERNION'
    if e.name not in USED: e.location=GONE; e.keyframe_insert('location',frame=1); USED[e.name]=1
    e.location=GONE; e.keyframe_insert('location',frame=B+r[0]-1)
    for f in r:
        q=fn(f); put(e,B+f,*(q if q else (GONE,None,None)))
    e.location=GONE; e.keyframe_insert('location',frame=B+r[-1]+1)
def val(o,path,k,v,f=None):                        # one constant per shot
    B=BASE[k]
    for f_ in (B-PRE-1,B+TI[k]['frames']+5): setattr(o,path,v); o.keyframe_insert(path,frame=f_)
# ---------------------------------------------------------------- Ved
REST_L,REST_R=(-.33,-.05,-.04),(.33,-.05,-.04)
def ved(k,hip,yaw=[(0,0)],ch=[(0,(0,0,0))],hd=[(0,(0,0,0))],L=[(0,REST_L)],R=[(0,REST_R)],Ls='c',Rs='c',Lp=[(0,(1,.2,0))],Rp=[(0,(-1,.2,0))],Ld=None,Rd=None,Lc=[(0,'relax')],Rc=[(0,'relax')],fL=None,fR=None,fyaw=None,face=[(0,'calm')],look=[(0,(0,0))],blink=(),sq=[(0,1)],skew=[(0,0)],air=None,hz=(2.6,2.4,3.2,3.6),talk=1,Lpo=(-.75,.9,-.35),Rpo=(.75,.9,-.35)):
    r=list(rng(k)); B=BASE[k]; T=lambda q:[tr(q,f) for f in r]; s=TI[k]
    sp=lambda q,h,z:spring(T(q),h,z)
    vis=[VIS[v] for v in s['visemes']] if WHO=='ved' and talk else []; env=s['envelope'] if WHO=='ved' and talk else []; ld=round(s['lead']*30); k0=k; k=k+SEED.setdefault(WHO,len(SEED)*13)
    def vat(f): i=f-ld; return Vector(vis[i]) if 0<=i<len(vis) else Vector((0,1,0))
    def eat(f): i=f-ld; return env[i] if 0<=i<len(env) else 0
    mo=spring([Vector((vat(f+1).x*(.55+.45*min(1,eat(f+1)*1.3)),vat(f+1).y,0)) for f in r],11,.85)
    en=spring([eat(f) for f in r],3.2,.8)
    H=sp(hip,hz[0],.62); Y=sp(yaw,hz[0],.7); C=sp(ch,hz[1],.5); D=sp(hd,hz[2],.55); HL=sp(L,hz[3],.58); HR=sp(R,hz[3]*.94,.55); SQ=sp(sq,5.5,.42); LO=sp(look,9,.85); SK=sp(skew,5,.6)
    PL,PR_=sp(Lp,4,.7),sp(Rp,4,.7); DL=sp(Ld,4,.6) if Ld else None; DR=sp(Rd,4,.6) if Rd else None
    cv=lambda q:spring([Vector(tr([(a,CUR[n_][:3]) for a,n_ in q],f)) for f in r],5,.7); cv2=lambda q:spring([Vector((*tr([(a,CUR[n_][3:]+(0,)) for a,n_ in q],f),)) for f in r],5,.7)
    cL,cL2,cR,cR2=cv(Lc),cv2(Lc),cv(Rc),cv2(Rc); bl,br_,lu,ll,sm=faces(face,r[0],r[-1]+1)
    feet={}
    for n,sd,ks in (('L',-1,fL),('R',1,fR)):
        if ks is None:
            p0=tr(hip,0); y0=tr(yaw,0); ks=[(0,tuple(Vector((p0[0],p0[1],0))+Euler((0,0,y0)).to_matrix()@Vector((sd*.115,.0,0))))]
        out=[]
        for f in r:
            p=tr(ks,f).copy(); lift=0
            for a,b in zip(ks,ks[1:]):
                if a[0]<f<b[0] and (Vector(a[1])-Vector(b[1])).length>.02: u=(f-a[0])/(b[0]-a[0]); lift=.075*sin(pi*u)
            p.z+=lift; out.append((p,lift))
        feet[n]=out
    for i,f in enumerate(r):
        nod=en[i]*talk; br=.006*sin(f*.14); bz=0
        for b in blink:
            if 0<=f-b<=5: bz=max(bz,(0,1,1,1,.5,.15)[f-b])
        hp_=H[i].copy(); hp_.z+=br*.4-.004*nod; hp_.x+=wob(f+k*90,.02,.012); yw=Y[i]+wob(f+k*33,.018,.05)
        hr=(0,wob(f+k*17,.02,.02),yw); cr=(C[i].x+br*1.2+.025*nod,C[i].y+wob(f+11+k*5,.022,.03),C[i].z+wob(f+k*71,.025,.05)); dr=(D[i].x+.075*nod-.02,D[i].y+wob(f+k*9,.03,.05)+.02*nod*sin(f*.21),D[i].z+wob(f+k*3,.024,.06))
        w=SQ[i]**-.5; Mc=Matrix.LocRotScale(hp_,Euler(hr),Vector((w,w,SQ[i])))@Euler(cr).to_matrix().to_4x4(); Rc3=Mc.to_3x3().normalized()
        p=dict(hip=hp_,hipr=hr,ch=cr,hd=dr,sq=SQ[i])
        for n,sd,h,sp_,pn,dd,c1,c2,po in (('L',-1,HL,Ls,PL,DL,cL,cL2,Lpo),('R',1,HR,Rs,PR_,DR,cR,cR2,Rpo)):
            wd=h[i]+(Vector((0,-.02,.035))*nod if sp_=='c' else Vector()); wr=Mc@wd if sp_=='c' else wd; rot=(lambda v:Rc3@v) if sp_=='c' else (lambda v:v)
            p['h'+n]=(wr,rot(pn[i]),rot(dd[i]) if dd else None,tuple(c1[i])+tuple(c2[i])[:2],Rc3@Vector(po))
            ft,li=feet[n][i]; p['f'+n]=(ft,(yw if fyaw is None else tr(fyaw,f))+sd*.20,-li*2.2)
        q=mo[i]; p.update(brL=tuple(bl[i]+Vector((1,1,1))*.008*nod),brR=tuple(br_[i]+Vector((1,1,1))*.008*nod),lidL=(max(lu[i],bz),max(ll[i],bz*.7)),lidR=(max(lu[i],bz),max(ll[i],bz*.7)),look=(LO[i].x+wob(f+k,.12,.025),LO[i].y),mouth=(max(0,q.x),q.y,sm[i]),skew=SK[i])
        pose(p,B+f)
        LASTP[(WHO,f)]=(Mc,dr)
LASTP={}
def headtop(n,f,off=(0,0,.60)):
    Mc,dr=LASTP[(n,f)]; return (Mc@Matrix.LocRotScale(V3((0,0,.64)),Euler(dr),None))@V3(off),(Mc.to_3x3().normalized()@Euler(dr).to_matrix()).to_quaternion()
# ---------------------------------------------------------------- camera: an operator who reacts a little late
def cam(k,pos,aim,lens=[(0,40)],foc=None,fst=3.2,hits=(),roll=[(0,0)],hz=2.0,amp=1):
    r=list(rng(k)); B=BASE[k]; P=spring([tr(pos,f) for f in r],hz,.8); A=spring([tr(aim,f) for f in r],hz,.72); Lz=spring([tr(lens,f) for f in r],hz,.85); Rl=[tr(roll,f) for f in r]
    for i,f in enumerate(r):
        h=sum(a*math.exp(-(f-t)/5)*(f>=t) for t,a in hits); u=f/TI[k]['frames']
        p=P[i]+Vector((wob(f+k*55,.032,.030*amp),wob(f+99+k*5,.028,.02*amp),wob(f+40+k*7,.035,.022*amp))); a=A[i]+Vector((wob(f+7,.045,.020*amp)+.020*h*sin(f*2.1),0,wob(f+70,.05,.018*amp)+.045*h*cos(f*2.6)))
        q=(a-p).to_track_quat('-Z','Y')@Q(0,0,Rl[i]+wob(f+20+k*3,.03,.010)+.008*h*sin(f*1.9)); put(CAM,B+f,p,q)
        d=CAM.data; d.lens=Lz[i]; d.keyframe_insert('lens',frame=B+f); d.dof.focus_distance=max(.3,((tr(foc,f) if foc else a)-p).length); d.dof.keyframe_insert('focus_distance',frame=B+f)
    val(CAM.data.dof,'aperture_fstop',k,fst)
RY=lambda a,z=0: Q(0,a,0)@Q(0,0,z)
def squish(f,l): return 1 if f<l else 1+.10*math.exp(-(f-l)/3)*cos((f-l)*1.5)

def act(n,k,hip,**kw):
    """move one cast member through shot k (only Ved speaks)"""
    global WHO
    use(n); WHO=n; ved(k,hip,**kw); WHO='ved'
def walk(n,k,a,b,f0,f1,z=.885,step=11,**kw):
    """a natural walk from a to b: planted feet, hips that rise and sway, arms that swing against the legs"""
    a,b=Vector((*a,0)),Vector((*b,0)); d=b-a; L_=d.length; u=d.normalized(); y=math.atan2(u.x,-u.y); m=max(2,round((f1-f0)/step)); sd=Euler((0,0,y)).to_matrix()@Vector((1,0,0)); hip=[];fl=[];fr=[];l=[];r_=[];ch=[]
    fl.append((f0,tuple(a-sd*.1))); fr.append((f0,tuple(a+sd*.1)))
    for i in range(m+1):
        f=f0+(f1-f0)*i/m; p=a+d*i/m; hip.append((f,(p.x,p.y,z-.018),'l')); hip.append((f+step*.5,(p.x+u.x*L_/m/2,p.y+u.y*L_/m/2,z+.012),'l')) if i<m else None
        sg=1 if i%2 else -1; l.append((f,(-.31,-.05-.17*sg,-.02))); r_.append((f,(.31,-.05+.17*sg,-.02))); ch.append((f,(.06,0,.10*sg)))
        if i<m:
            q=a+d*min(1,(i+1.0)/m); tgt=fl if i%2==0 else fr; s_=-1 if i%2==0 else 1; tgt.append((f+1,tgt[-1][1])); tgt.append((f+step*.95,tuple(q+sd*.1*s_)))
    q=b; tl=fl if m%2==0 else fr; tl.append((f1+1,tl[-1][1])); tl.append((f1+9,tuple(b+sd*.1*(-1 if m%2==0 else 1))))
    o=dict(yaw=[(0,y)],fyaw=[(0,y)],ch=ch,L=l,R=r_,fL=fl,fR=fr); o.update(kw); act(n,k,hip,**o)
def area(n,loc,to,pw,size,col):
    d=bpy.data.lights.new(n,'AREA'); d.energy=pw; d.size=size; d.color=col; o=_link(bpy.data.objects.new(n,d)); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
def light_rig(name,c=(0,0,1.2),sz=1,drawn=False,sun=1,rimk=1,key=1):
    """one of the atlas light kinds around point c; sun lights the whole world, the two areas shape the people"""
    kc,ke,kp,fi,ri,(ws,wc),ex=LIGHT[name]; c=Vector(c); d=bpy.data.lights.new('sun','SUN'); d.energy=(3.1 if drawn else 3.4)*max(.45,ke)*sun; d.angle=.03 if ke>.8 else .25; d.color=Vector(kc).lerp(Vector((1,1,1)),.55 if drawn else .15); o=_link(bpy.data.objects.new('sun',d)); o.rotation_euler=(-Vector(kp)).to_track_quat('-Z','Y').to_euler()
    area('fill',c+Vector((3.4,-4.2,.8))*sz,c,70*fi*sz*sz*key,3*sz,(.74,.84,1)); area('rim',c+Vector((2.4,1.9,2.2))*sz,c,190*ri*sz*sz*rimk,1*sz,(.75,.88,1)); area('rim2',c+Vector((-2.4,1.8,1.5))*sz,c,90*ri*sz*sz*rimk,1*sz,(1,.82,.58))
    W_=S.world or bpy.data.worlds.new('w'); S.world=W_; W_.use_nodes=True; g=next(x for x in W_.node_tree.nodes if x.type=='BACKGROUND'); g.inputs[0].default_value=(*wc,1); g.inputs[1].default_value=ws*1.25; S.view_settings.exposure=ex
cd_=bpy.data.cameras.new('cam'); CAM=_link(bpy.data.objects.new('cam',cd_)); CAM.rotation_mode='QUATERNION'; S.camera=CAM; cd_.dof.use_dof=True; cd_.clip_end=900
