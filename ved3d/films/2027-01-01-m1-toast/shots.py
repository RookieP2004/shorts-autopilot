import json
TI=json.load(open(os.path.join(D_,'timing.json')))['scenes']; GAP=30; PRE=14
BASE=[]; b_=40
for s in TI: BASE.append(b_); b_+=s['frames']+GAP
S.frame_start,S.frame_end=1,b_
Q=lambda *e: Euler(e).to_quaternion()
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
    vis=[VIS[v] for v in s['visemes']]; env=s['envelope']; ld=round(s['lead']*30)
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
        LASTP[(k,f)]=(Mc,dr)
LASTP={}
def headtop(k,f,off=(0,0,.60)):
    Mc,dr=LASTP[(k,f)]; return (Mc@Matrix.LocRotScale(V3((0,0,.64)),Euler(dr),None))@V3(off),(Mc.to_3x3().normalized()@Euler(dr).to_matrix()).to_quaternion()
# ---------------------------------------------------------------- camera: an operator who reacts a little late
def cam(k,pos,aim,lens=[(0,40)],foc=None,fst=3.2,hits=(),roll=[(0,0)],hz=2.0,amp=1):
    r=list(rng(k)); B=BASE[k]; P=spring([tr(pos,f) for f in r],hz,.8); A=spring([tr(aim,f) for f in r],hz,.72); Lz=spring([tr(lens,f) for f in r],hz,.85); Rl=[tr(roll,f) for f in r]
    for i,f in enumerate(r):
        h=sum(a*math.exp(-(f-t)/5)*(f>=t) for t,a in hits); u=f/TI[k]['frames']
        p=P[i]+Vector((wob(f+k*55,.032,.030*amp),wob(f+99+k*5,.028,.02*amp),wob(f+40+k*7,.035,.022*amp))); a=A[i]+Vector((wob(f+7,.045,.020*amp)+.020*h*sin(f*2.1),0,wob(f+70,.05,.018*amp)+.045*h*cos(f*2.6)))
        q=(a-p).to_track_quat('-Z','Y')@Q(0,0,Rl[i]+wob(f+20+k*3,.03,.010)+.008*h*sin(f*1.9)); put(CAM,B+f,p,q)
        d=CAM.data; d.lens=Lz[i]; d.keyframe_insert('lens',frame=B+f); d.dof.focus_distance=max(.3,((tr(foc,f) if foc else a)-p).length); d.dof.keyframe_insert('focus_distance',frame=B+f)
    val(CAM.data.dof,'aperture_fstop',k,fst)
def table(k,x=.75,y=.1,H=None,props=True,bd=None,knife=True):
    for f in rng(k):
        if f in (-PRE,TI[k]['frames']+4) or H:
            h=H(f) if H else .86; put(TB,BASE[k]+f,V3((x,y,0))); put(TP,BASE[k]+f,V3((0,0,h)))
            for i in range(4): put(O[f'lg{i}'],BASE[k]+f,None,None,(1,1,h-.05))
    val(PR,'scale',k,(1,1,1) if props else (.001,)*3); val(KN,'scale',k,(1,1,1) if knife else (.001,)*3); val(BD,'location',k,bd or (.44,-.18,0))
def lights(k,key=1,fill=1,rim=1,bgl=1,spot=0,sloc=(.75,-.3,3.3),sto=(.75,.1,.6),world=.32,pend=(.9,.35,4.4),tape=True,fs=None):
    e={'key':330,'fill':75,'rim':230,'rim2':170,'win':55,'bgl':120}; m={'key':key,'fill':fill,'rim':rim,'rim2':rim,'win':key,'bgl':bgl}
    for n,v in e.items():
        if fs:
            for f,g in fs: O[n].data.energy=v*(m[n]*(1-g)+g*(.16 if n!='rim' else .5)); O[n].data.keyframe_insert('energy',frame=BASE[k]+f)
        else: val(O[n].data,'energy',k,v*m[n])
    o=O['spot']; val(o,'location',k,sloc); val(o,'rotation_euler',k,(Vector(sto)-Vector(sloc)).to_track_quat('-Z','Y').to_euler())
    if fs:
        for f,g in fs: o.data.energy=spot*g; o.data.keyframe_insert('energy',frame=BASE[k]+f)
    else: val(o.data,'energy',k,spot)
    val(pl,'location',k,pend); val(CT,'location',k,(0,1.75,1.02) if tape else (0,0,-9))
def fall(f,tip,rel,land,H,total,xe=.10,y=-.05,drift=.30,bounce=.045,slide=0):
    """toast: lies on the table, slides, tips over the edge, tumbles, lands with a hop"""
    A0=.62
    if f<=tip: k=max(0,min(1,(f-tip+slide)/slide)) if slide else 1; return V3((xe+.02+.20*(1-ez(k,'s')),y,H+.022)),0
    if f<=rel: k=(f-tip)/(rel-tip); a=A0*k*k; return V3((xe+.02-.055*k-.02*k*k,y,H+.022-.060*k*k)),-a
    T=land-rel; x0=xe-.055; z0=H-.038; w0=2*A0/(rel-tip)*T; u=(f-rel)/T
    if u<1: v=.25; return V3((x0-drift*u,y,z0-(z0-.024)*(v*u+(1-v)*u*u))),-(A0+(total-A0)*(u*.92+.08*u*u))
    g=(f-land)/9; h=bounce*4*g*(1-g) if g<1 else 0
    return V3((x0-drift*(1+.06*min(1,g)),y,.024+h)),-total-(.10*sin(pi*g)*(1-g) if g<1 else 0)
RY=lambda a,z=0: Q(0,a,0)@Q(0,0,z)
def squish(f,l): return 1 if f<l else 1+.10*math.exp(-(f-l)/3)*cos((f-l)*1.5)
def puffs(k,t,c,n=10,r_=.30,s_=1):
    for i in range(n):
        a=2*pi*i/n+i*.3
        def fn(f,i=i,a=a):
            u=(f-t)/(11+i%3*3)
            if u<0 or u>1: return None
            g=1-(1-u)**3; return V3((c[0]+cos(a)*(.10+r_*g),c[1]+sin(a)*(.08+r_*.7*g),c[2]+.03+.10*g*(i%2+.4))),None,max(.01,min(1,u*6)*(1-u)**1.2*s_)
        show(PF[i],k,fn)
def drops(sp_,k,t,loc,sc=1,z=0):
    sz=spring([0 if f<t else sc for f in rng(k)],7,.45); r0=rng(k)[0]; show(sp_,k,lambda f:None if f<t else (V3(loc),Q(0,0,z),max(.01,sz[f-r0])))
ALL=range(15)
def shot0():
    k=0; table(k); lights(k,tape=False); L=15
    show(TT,k,lambda f:(lambda q:(q[0],RY(q[1],.15),(squish(f,L),)*2+(2-squish(f,L),)))(fall(f,-9,0,L,.86,pi)))
    drops(SP[0],k,L,(-.25,-.05,0),1.3,.4); puffs(k,L,(-.25,-.05,0),8,.25,.8)
    ved(k,[(0,(-.78,.30,.88)),(6,(-.72,.26,.84)),(14,(-.66,.18,.74)),(26,(-.72,.25,.80)),(36,(-.76,.28,.885))],[(0,.55),(14,.75),(34,.15)],[(0,(.10,0,.1)),(12,(.62,0,.1)),(24,(.55,0,0)),(38,(.06,-.05,0))],[(0,(.05,0,.1)),(10,(-.15,.1,.1)),(18,(.30,0,0)),(32,(.35,0,0)),(40,(.02,.10,-.10))],
        L=[(0,(-.45,-.25,1.05)),(5,(-.5,-.05,1.15)),(13,(-.34,-.34,.55),'i'),(24,(-.36,-.30,.58)),(38,(-.98,-.02,.95))],R=[(0,(-.20,-.25,1.10)),(5,(-.3,0,1.2)),(12,(-.02,-.30,.60),'i'),(24,(-.06,-.28,.62)),(38,(-.46,-.02,.92))],Ls='w',Rs='w',Lp=[(0,(0,-.2,1)),(36,(.6,-.6,.6))],Rp=[(0,(0,-.2,1)),(36,(-.6,-.6,.6))],Ld=[(0,(.5,-1,0)),(36,(-.2,-1,-.2))],Rd=[(0,(.3,-1,0)),(36,(.2,-1,-.2))],Lc=[(0,'spread'),(36,'open')],Rc=[(0,'spread'),(36,'open')],
        face=[(0,'shock'),(20,'worry'),(33,'deadpan')],look=[(0,(.2,-.1)),(8,(.25,-.5)),(28,(.1,-.55)),(33,(-.05,.05))],blink=(29,),hz=(3.2,3,4,5.5))
    cam(k,[(0,(-.10,-2.75,.42)),(49,(-.16,-2.45,.46))],[(0,(-.22,0,.98)),(14,(-.24,0,.90)),(34,(-.38,0,1.08))],[(0,33),(49,35)],fst=4,hits=((L,1.2),),roll=[(0,-.03),(49,.02)])
def shot1():
    k=1; table(k); lights(k); P0_=V3((-.30,-.20,.022))
    show(TT,k,lambda f:(P0_,Q(0,pi,.25),1)); drops(SP[0],k,-PRE,(-.30,-.20,0),1.3,.4)
    spots=[(-.30,-.20,.25),(-.98,-.55,-.6),(.36,-.62,.9),(-.72,-1.02,2.2),(.02,-.95,-.3),(.62,-1.20,1.4)]
    for i,(x,y,z) in enumerate(spots):
        show(CH[i],k,lambda f,x=x,y=y,z=z:(V3((x,y,0)),Q(0,0,-z),1)); ap=8+0*i
        show(TN[i],k,lambda f,x=x,y=y,i=i:None if (i==0 and f<14) else (V3((x+.27,y-.08+.0,0 if i else .25*max(0,1-(f-14)/4)**2)),None,1))
        if i: show(G[i],k,lambda f,x=x,y=y,z=z:(V3((x,y,.022)),Q(0,pi,z),1))
        if i in (1,2): drops(SP[i],k,-PRE,(x,y,0),.85,z)
    c=O['ch0c'].data
    for f,v in ((-PRE,0),(0,0),(13,1)): c.bevel_factor_end=v; c.keyframe_insert('bevel_factor_end',frame=BASE[k]+f)
    mh=[(0,(-.16,-.14,.52)),(16,(-.36,-.16,.47)),(34,(-.22,-.18,.50)),(50,(-.10,-.06,.66))]
    ved(k,[(0,(-.34,.50,.42)),(40,(-.33,.48,.44)),(52,(-.34,.52,.47))],[(0,.04)],[(0,(.66,0,0)),(38,(.60,.03,0)),(48,(.30,.02,0))],[(0,(.02,.05,0)),(20,(.05,-.10,.05)),(40,(.05,.05,0)),(47,(-.22,.12,0))],
        R=mh,Rs='w',Rp=[(0,(-1,0,.2))],Rd=[(0,(-.2,-.5,.8))],Rc=[(0,'grip')],L=[(0,(-.62,.16,.50))],Ls='w',Lp=[(0,(0,-.2,-1))],Ld=[(0,(.1,-1,-.3))],Lc=[(0,'hold')],fL=[(0,(-.56,.34,0))],fR=[(0,(-.10,.34,0))],fyaw=[(0,0)],
        face=[(0,'suspect'),(42,'deadpan')],look=[(0,(.0,-.45)),(18,(-.1,-.5)),(38,(.05,-.45)),(43,(0,.02))],blink=(39,58),Lpo=(-1,-.2,.2),Rpo=(1,-.1,.1))
    def mg(f): Mw=O['handR']; i=f; return None
    r=list(rng(k)); hs=spring([tr(mh,f) for f in r],3.6*.94,.55); show(MG,k,lambda f:(hs[f-r[0]]+V3((-.05,-.13,.26)),Q(-.25,0,-.1),1))
    cam(k,[(0,(-.20,-1.75,1.02)),(36,(-.24,-1.68,1.00)),(47,(-.22,-3.15,2.05))],[(0,(-.30,.05,.66)),(36,(-.30,.05,.68)),(47,(-.20,-.12,.52))],[(0,36),(47,35)],foc=[(0,V3((-.3,0,.6)))],fst=5,hz=2.6)
def shot2():
    k=2; table(k,x=6); lights(k,tape=False); um=V3((.05,.02,1.0)); random.seed(7); cgt=89
    n_=0
    for i,e in enumerate(RN):
        x=random.uniform(-1.35,1.35); y=random.uniform(-1.3,1.5); t0=random.uniform(-24,104); 
        if i%6==0: x,y=random.uniform(-.45,.45),random.uniform(-.5,.4)
        sp=random.uniform(-9,9); ax=random.uniform(0,6); un=(x*x+(y-.02)**2)<.36; ztop=2.44-.30*((x*x+(y-.02)**2)**.5/.66)**2; up=random.random()<.38; ox=x*1.9+(.5 if x>=0 else -.5); oy=y*1.3-.25; z0=4.6; vy=.17; rz=.024+i*.0013
        def fn(f,rz=rz,x=x,y=y,t0=t0,sp=sp,ax=ax,un=un,ztop=ztop,up=up,ox=ox,oy=oy,i=i):
            u=f-t0
            if u<0: return None
            fl=Q(.035*sin(i*2.3),(0 if up else pi)+.03*sin(i*1.7),ax); q=lambda a:Q(a*.7,a,ax)
            th=(4.6-(ztop if un else rz))/.17
            if u<th: return V3((x,y,4.6-.17*u)),q(sp*u/30),1
            u-=th
            if not un: h=.10*max(0,1-u/7)*abs(sin(u*.45)); return V3((x,y,rz+h)),fl.slerp(q(sp*th/30),math.exp(-u/2.2)),1
            T_=14; g=min(1,u/T_); z=ztop*(1-g)+rz*g+4*.42*g*(1-g); return V3((x+(ox-x)*g,y+(oy-y)*g,z)),q(sp*th/30+u*.35).slerp(fl,ss(.75,1,g)),1
        show(e,k,fn)
    hh=[(0,(.22,-.20,1.28)),(90,(.20,-.20,1.30))]
    ved(k,[(0,(0,.20,.89)),(20,(.03,.20,.86)),(26,(0,.2,.89)),(50,(-.03,.2,.86)),(57,(0,.2,.89)),(95,(0,.2,.89))],[(0,.05)],[(0,(.02,0,0)),(20,(.14,.05,0)),(30,(0,0,0)),(50,(.14,-.05,0)),(60,(0,0,0)),(80,(.02,-.06,-.1))],[(0,(-.12,.05,.1)),(20,(.12,-.05,0)),(32,(-.18,.1,-.2)),(50,(.12,.08,0)),(62,(-.05,0,.1)),(84,(.02,-.08,-.15)),(92,(.20,-.05,-.28)),(102,(.02,.10,0))],
        R=hh,Rs='w',Rp=[(0,(-1,0,0))],Rd=[(0,(-.3,-1,0))],Rc=[(0,'fist')],L=[(0,REST_L),(66,REST_L),(78,(-.34,-.36,.16)),(cgt,(-.34,-.36,.17)),(cgt+3,(-.34,-.37,.09)),(cgt+9,(-.34,-.37,.15))],Lp=[(0,(1,.2,0)),(66,(1,.2,0)),(78,(0,0,1))],Ld=[(0,(0,0,-1)),(66,(0,0,-1)),(78,(-.15,-1,.05))],Lc=[(0,'relax'),(70,'open')],
        face=[(0,'worry'),(20,'squeeze'),(27,'worry'),(50,'squeeze'),(57,'suspect'),(78,'calm'),(98,'deadpan')],look=[(0,(.1,.45)),(24,(0,.1)),(34,(-.3,.5)),(56,(0,.1)),(70,(-.15,.45)),(84,(-.3,.1)),(cgt,(-.35,-.4)),(100,(0,.02))],blink=(20,50,97),Rpo=(1,.1,-1))
    r=list(rng(k)); hs=spring([tr(hh,f) for f in r],3.6*.94,.55); ks=spring([.04*sin(f*.25)+(.10 if f%19<3 else 0) for f in r],5,.4)
    show(UM,k,lambda f:(hs[f-r[0]]+V3((-.02,-.05,.10-.25*ks[f-r[0]])),Q(.06,ks[f-r[0]]*.6-.05,f*.006),1))
    def ct(f):
        Mc,_=LASTP[(k,f)]; hp=Mc@(V3((-.34,-.36,.17))+V3((-.02,-.10,.045)))
        if f<cgt-26: return None
        if f<cgt: return V3((hp.x,hp.y,hp.z+.15*(cgt-f))),Q(0,pi+(cgt-f)*.25,.3),1
        d=-.08*math.exp(-(f-cgt)/3)*sin((f-cgt)*.9); return V3((hp.x,hp.y,hp.z+d)),Q(0,pi,.3),1
    show(TT,k,ct)
    cam(k,[(0,(.30,-4.3,.75)),(60,(.12,-3.75,1.05)),(112,(-.10,-2.9,1.35))],[(0,(0,0,1.45)),(70,(-.02,0,1.45)),(112,(-.10,0,1.42))],[(0,31),(112,34)],fst=5,hits=((20,.3),(50,.3)))
def shot3():
    k=3; table(k,x=6); lights(k,tape=False,rim=.7,pend=(3.4,1,4.4)); n=0; dn=62
    for i,e in enumerate(RN):
        c_,r_=i%10,i//10; x=(c_-4.5)*.315; y=.95-r_*.30; t=6+i*.62
        def fn(f,x=x,y=y,t=t,i=i):
            z=.022; a=0
            if i<dn and f>t:
                u=min(1,(f-t)/11); z+=.34*4*u*(1-u); a=pi*ez(u,'s'); 
                if u>=1: z+=.02*max(0,1-(f-t-11)/5)*abs(sin((f-t)*.6))
            return V3((x,y,z)),Q(0,a,.04*sin(i*3.1)),.86
        show(e,k,fn)
    ved(k,[(0,(-.80,1.72,.89))],[(0,.20)],[(0,(.10,0,0)),(40,(.14,0,0)),(60,(.02,0,0))],[(0,(.25,0,.2)),(20,(.25,0,-.2)),(40,(.30,0,.15)),(58,(-.20,0,0))],L=[(0,(-.10,-.24,.26))],R=[(0,(.12,-.25,.22))],Lp=[(0,(0,1,.2))],Rp=[(0,(0,1,.2))],Ld=[(0,(1,-.1,.15))],Rd=[(0,(-1,-.1,.1))],Lc=[(0,'hold')],Rc=[(0,'hold')],face=[(0,'suspect'),(56,'shock')],look=[(0,(-.3,-.5)),(20,(.3,-.5)),(40,(0,-.55)),(58,(0,.25))],blink=(30,),Lpo=(-1,.2,-.6),Rpo=(1,.2,-.6))
    cam(k,[(0,(-.55,-2.9,2.5)),(50,(.10,-3.1,3.9)),(84,(.20,-3.0,4.25))],[(0,(-.35,.35,.1)),(50,(0,.28,.25)),(84,(0,.36,.30))],[(0,32),(84,30)],fst=9,hz=1.4)
def shot4():
    k=4; table(k,x=0,y=-.30,props=False,bd=(.02,-.10,0),knife=False); lights(k,key=.45,fill=.6,rim=1.1,bgl=.55,spot=170,sloc=(.0,-.35,2.35),sto=(0,-.35,.9),world=.2,pend=(0,-.30,4.28)); hit=17
    for f in rng(k): put(pl,BASE[k]+f,None,(.10*sin(f*.10+.6),.16*sin(f*.115),0))
    for f in rng(k): g=max(0,f-hit); q=math.exp(-g/7)*(f>=hit); put(BB,BASE[k]+f,V3((0,0,.02+.05*abs(sin(g*.5))*q)),(0,0,.10*sin(f*1.9)*(.25+q)),(1+.10*q*sin(g*1.1),1+.1*q*sin(g*1.1),1-.18*q*sin(g*1.1)))
    sl=[(0,(-.34,-.05,1.18)),(11,(-.40,.05,1.46)),(hit,(-.33,-.18,.93),'i')]
    ved(k,[(0,(0,.34,.89)),(11,(0,.36,.90)),(hit,(0,.32,.86)),(30,(0,.30,.86))],[(0,0)],[(0,(.10,0,0)),(11,(-.10,0,0)),(hit,(.40,0,0)),(32,(.46,-.03,.0)),(50,(.48,.04,0))],[(0,(.0,0,0)),(11,(-.18,0,0)),(hit,(.10,0,0)),(32,(-.10,.08,0)),(44,(-.02,-.08,0))],
        L=sl+[(28,(-.33,-.18,.93)),(35,(-.16,-.20,1.16)),(40,(-.10,-.26,1.10),'o')],R=[(a,(-x[0],*x[1:]),*e) for a,x,*e in sl],Ls='w',Rs='w',Lp=[(0,(0,0,-1)),(28,(0,0,-1)),(35,(.5,.2,-.6))],Rp=[(0,(0,0,-1))],Ld=[(0,(.2,-1,0)),(28,(.2,-1,0)),(37,(.40,-.55,-.62))],Rd=[(0,(-.2,-1,0))],Lc=[(0,'flat'),(28,'flat'),(34,'point')],Rc=[(0,'flat')],
        face=[(0,'suspect'),(13,'angry')],look=[(0,(0,-.1)),(13,(0,-.38)),(28,(0,0)),(38,(.0,-.40))],blink=(25,),sq=[(0,1),(hit,.95),(hit+4,1)],hz=(3.2,3.2,3.6,5.2),Lpo=(-1,.5,-.1),Rpo=(1,.5,-.1))
    cam(k,[(0,(.42,-2.35,1.30)),(55,(.16,-2.0,1.30))],[(0,(0,0,1.36)),(30,(0,0,1.32)),(55,(0,0,1.28))],[(0,42),(55,44)],fst=4,hits=((hit,1.3),),roll=[(0,.05),(55,.02)])
def shot5():
    k=5; table(k,bd=(.44,.20,0)); lights(k); TI_,RE,LA=33,40,52
    def b(f):
        if f<=TI_: u=ez(max(0,min(1,(f-4)/(TI_-4))),'s'); return V3((.44-.32*u,-.05,.884)),0
        return fall(f,TI_,RE,LA,.86,pi)
    show(TBB,k,lambda f:(lambda q:(q[0],RY(q[1],.0),(squish(f,LA),)*2+(1,)))(b(f))); puffs(k,LA,(-.25,-.05,0),9,.25,.7)
    show(CH[0],k,lambda f:(V3((-.95,-.5,0)),Q(0,0,.5),1)); show(G[1],k,lambda f:(V3((-.95,-.5,.022)),Q(0,pi,-.5),1))
    px=lambda f:b(min(f,TI_))[0].x
    ved(k,[(0,(.95,.72,.87))],[(0,-.30)],[(0,(.30,0,-.1)),(30,(.50,-.05,-.1)),(44,(.20,0,0))],[(0,(-.05,0,.2)),(8,(-.15,.10,.28)),(40,(.05,.05,0)),(54,(.10,-.06,0)),(62,(-.10,.12,.22))],
        L=[(0,(.70,.06,1.01)),(4,(.69,.06,.99)),(TI_,(.36,.06,.99)),(42,(.50,.16,1.10)),(56,(.62,.22,1.12))],Ls='w',Lp=[(0,(0,0,-1))],Ld=[(0,(-.9,-.45,-.32)),(40,(-.8,-.5,.1))],Lc=[(0,'point'),(44,'hold')],R=[(0,(1.30,.28,.95))],Rs='w',Rp=[(0,(0,0,-1))],Rd=[(0,(-.2,-1,-.1))],Rc=[(0,'flat')],
        face=[(0,'sly'),(36,'calm'),(54,'deadpan')],look=[(0,(.1,.02)),(36,(-.35,-.3)),(50,(-.35,-.6)),(60,(.10,.02))],blink=(18,57),Lpo=(-1,.3,.3),hz=(2.6,2.4,3.2,5))
    cam(k,[(0,(.34,-1.85,2.25)),(28,(.24,-1.85,2.20)),(50,(.10,-2.85,1.10))],[(0,(.46,.08,1.02)),(28,(.38,.08,.98)),(50,(.24,0,.80))],[(0,37),(50,34)],fst=5,hz=2.6,hits=((LA,.8),))
def shot6():
    k=6; table(k); lights(k,spot=900,fs=((-PRE,0),(44,0),(54,1),(TI[k]['frames']+4,1)),sloc=(.75,-.35,3.5),sto=(.75,.1,.5))
    ved(k,[(0,(-.55,.05,.89)),(40,(-.56,.08,.89)),(50,(-.66,.12,.87))],[(0,-.10),(40,-.05),(50,.50)],[(0,(.08,.03,0)),(36,(.14,.03,0)),(50,(-.06,-.05,.2))],[(0,(.10,.05,-.1)),(16,(.12,-.05,-.05)),(28,(.06,.06,0)),(40,(.10,0,.55)),(50,(.05,0,.55))],
        L=[(0,(-.06,-.25,.42)),(36,(-.05,-.25,.43)),(46,(-.34,-.10,.10))],Lp=[(0,(.2,1,0)),(40,(1,.2,0))],Ld=[(0,(.35,.15,1)),(40,(0,-.2,-1))],Lc=[(0,'hold'),(40,'relax')],R=[(0,(.08,-.24,.14)),(38,(.10,-.25,.16)),(44,(.10,-.10,.45)),(51,(.52,-.20,.34),'o')],Rp=[(0,(-.2,1,.2)),(44,(0,0,-1))],Rd=[(0,(-1,-.1,.1)),(44,(.3,-.5,.6)),(51,(.9,-.35,-.12))],Rc=[(0,'hold'),(44,'point')],
        face=[(0,'suspect'),(34,'sly'),(52,'angry')],look=[(0,(-.35,-.15)),(14,(.30,-.10)),(26,(0,.0)),(36,(.55,-.15)),(52,(.35,-.25))],blink=(22,),hz=(2.6,2.6,3,4.6),Lpo=(-.8,.2,-.8),Rpo=(.9,.3,-.6))
    cam(k,[(0,(-.42,-1.85,1.72)),(42,(-.50,-1.55,1.74)),(54,(.18,-3.35,1.15)),(80,(.26,-3.0,1.10))],[(0,(-.55,0,1.70)),(42,(-.55,0,1.72)),(54,(.22,0,1.06)),(80,(.30,0,1.02))],[(0,46),(42,48),(54,34),(80,35)],foc=[(0,V3((-.55,-.1,1.7))),(44,V3((-.55,-.1,1.7))),(54,V3((.6,-.2,.8)))],fst=3.2,hz=3.2,hits=((60,1.2),))
def shot7():
    k=7; table(k,bd=(.46,.20,0)); lights(k); tip,rel=18,44
    def b(f):
        if f<=rel: return fall(f,tip,rel,rel+200,.86,pi,slide=20)
        u=(f-rel)/30; return V3((.045-.10*u,-.05,.822-.10*u-.085*u*u)),-(.62+.95*u+.28*u*u)
    show(TT,k,lambda f:(lambda q:(q[0],RY(q[1]),1))(b(f)))
    w=spring([0 if f<66 else 1 for f in rng(k)],4,.55); r0=-PRE
    for f in rng(k):
        c_,a=b(f); g=max(.001,w[f-r0]); e1=-a+pi/2+.35; 
        if f<62: O['trail'].location=GONE
        else: O['trail'].location=V3((c_.x,-.05,c_.z))
        O['trail'].keyframe_insert('location',frame=BASE[k]+f)
        for i,p in enumerate(TR.splines[0].points): an=pi/2+.35+(-4.6*g)*(i/39)*-1+(-a)*1; p.co=(.215*cos(an),0,.215*sin(an),1); p.radius=.25+.75*i/39; p.keyframe_insert('co',frame=BASE[k]+f)
        an=pi/2+.35+4.6*g+(-a); put(AH,BASE[k]+f,GONE if f<62 else V3((c_.x+.215*cos(an),-.05,c_.z+.215*sin(an))),(0,-an,0))
    AH.location=GONE; AH.keyframe_insert('location',frame=BASE[k]-PRE-1); AH.keyframe_insert('location',frame=BASE[k]+TI[k]['frames']+5)
    ved(k,[(0,(-.62,1.15,.70)),(60,(-.58,1.10,.62))],[(0,.25)],[(0,(.45,0,.1)),(60,(.55,0,.1))],[(0,(-.15,.05,.1)),(30,(-.05,.12,.1)),(70,(.10,.05,.1))],L=[(0,(-.66,.80,.62))],R=[(0,(-.34,.78,.62))],Ls='w',Rs='w',Lp=[(0,(0,0,-1))],Rp=[(0,(0,0,-1))],Ld=[(0,(0,-.5,-1))],Rd=[(0,(0,-.5,-1))],Lc=[(0,'hold')],Rc=[(0,'hold')],fL=[(0,(-.80,1.0,0))],fR=[(0,(-.38,1.0,0))],fyaw=[(0,.1)],face=[(0,'suspect'),(36,'shock')],look=[(0,(.25,-.15)),(30,(.25,-.25)),(70,(.25,-.45))],blink=(28,),Lpo=(-1,0,.2),Rpo=(1,0,.2))
    cam(k,[(0,(.02,-1.55,1.14)),(44,(-.02,-1.42,1.02)),(93,(-.06,-1.38,.72))],[(0,(.06,0,.93)),(44,(.03,0,.88)),(93,(-.03,0,.62))],[(0,41),(93,41)],fst=2.2,foc=[(0,V3((.05,-.1,.88))),(93,V3((-.05,-.1,.6)))],hz=1.6,roll=[(0,.03),(93,-.04)])
def shot8():
    k=8; table(k,bd=(.46,.20,0)); lights(k); tip,rel,LA=0,8,33
    F=lambda f:fall(f,tip,rel,LA,.86,pi,drift=.34)
    show(TT,k,lambda f:(lambda q:(q[0],RY(q[1]),(squish(f,LA),)*2+(1,)))(F(f))); drops(SP[0],k,LA,(-.285,-.05,0),1.3,.4); puffs(k,LA,(-.285,-.05,0),9,.26,.8)
    gt=[8,15.5,21,26]
    for i,t in enumerate(gt):
        sz=spring([0 if f<40+i*4 else .95 for f in rng(k)],6,.5); show(G[i],k,lambda f,t=t,i=i,sz=sz:None if f<40+i*4 else (F(t)[0]+V3((0,.10,0)),RY(F(t)[1]),max(.01,sz[f+PRE])))
    g=spring([0 if f<52 else 1 for f in rng(k)],3,.8); pa=[F(8+25*i/39)[0]+V3((-.26,-.12,.0)) for i in range(40)]
    for f in rng(k):
        u=max(.001,min(1,g[f+PRE])); O['trail'].location=GONE if f<52 else V3((0,0,0)); O['trail'].keyframe_insert('location',frame=BASE[k]+f)
        pt=lambda q:(lambda a:V3((-.30-.30*sin(a),-.15,.46+.36*cos(a))))(pi*q*.96+.05)
        for i,p in enumerate(TR.splines[0].points): p.co=(*pt(u*i/39),1); p.radius=.3+.7*i/39; p.keyframe_insert('co',frame=BASE[k]+f)
        d=pt(u)-pt(u-.03); put(AH,BASE[k]+f,GONE if f<52 else pt(u),(0,math.atan2(d.x,d.z),0))
    AH.location=GONE; AH.keyframe_insert('location',frame=BASE[k]+TI[k]['frames']+5); O['trail'].location=GONE; O['trail'].keyframe_insert('location',frame=BASE[k]+TI[k]['frames']+5)
    ved(k,[(0,(-.95,.62,.84)),(30,(-.97,.64,.80)),(44,(-.97,.66,.88))],[(0,.45),(50,.30)],[(0,(.30,0,0)),(30,(.50,0,0)),(46,(.05,-.04,0))],[(0,(.05,0,.1)),(30,(.28,0,.1)),(44,(.10,.10,.1)),(66,(.02,-.08,-.25))],L=[(0,(-.34,-.12,.02)),(40,(-.34,-.12,.02)),(50,(-.10,-.28,.30))],Lp=[(0,(1,.2,0)),(46,(.1,1,0))],Ld=[(0,(0,-.4,-1)),(46,(.9,-.3,.3))],Lc=[(0,'spread'),(46,'hold')],R=[(0,(.30,-.28,.16)),(36,(.28,-.30,.12)),(52,(.42,-.32,.34)),(64,(.44,-.32,.10))],Rp=[(0,(0,0,1)),(50,(-.2,-.2,1))],Rd=[(0,(.2,-1,0)),(50,(.55,-.8,.1))],Rc=[(0,'spread'),(50,'open')],
        face=[(0,'shock'),(34,'squeeze'),(40,'worry'),(62,'deadpan')],look=[(0,(.35,-.1)),(20,(.40,-.45)),(34,(.35,-.6)),(50,(.40,-.3)),(66,(-.05,.03))],blink=(62,))
    cam(k,[(0,(-.20,-3.0,.80)),(87,(-.24,-2.75,.84))],[(0,(-.36,0,.92)),(87,(-.40,0,.92))],[(0,35),(87,36)],fst=6,hits=((LA,1),))
def shot9():
    k=9; table(k); lights(k); ft=V3((-.38,-.02,0))
    show(TT,k,lambda f:(ft+V3((.0,-.085,.118)),Q(.30,pi,.2),1)); drops(SP[0],k,-PRE,(-.36,-.18,0),.8,1.0)
    show(CH[1],k,lambda f:(V3((-1.05,-.35,0)),Q(0,0,.6),1)); show(G[1],k,lambda f:(V3((-1.05,-.35,.022)),Q(0,pi,-.6),1)); show(TN[1],k,lambda f:(V3((-.78,-.42,0)),None,1))
    ved(k,[(0,(-.50,.12,.89))],[(0,.10)],[(0,(.24,0,0)),(13,(.24,0,0)),(18,(.02,0,0))],[(0,(.48,0,.1)),(12,(.48,0,.1)),(18,(-.02,.0,-.08)),(30,(.0,.10,-.08))],L=[(0,(-.33,-.05,-.04))],R=[(0,(.33,-.05,-.04))],fL=[(0,(-.62,.10,0))],fR=[(0,tuple(ft))],fyaw=[(0,.05)],face=[(0,'worry'),(12,'deadpan')],look=[(0,(.1,-.55)),(13,(0,.03))],blink=(11,25),skew=[(0,0),(26,0),(31,-.8)],talk=0)
    cam(k,[(0,(-.42,-3.1,.80)),(39,(-.44,-2.65,.98))],[(0,(-.46,0,1.00)),(39,(-.47,0,1.12))],[(0,34),(39,36)],fst=5)
GROW=None
def growth():
    f0=-PRE; z=spring([.86 if f<29 else .80 if f<33 else 3.05 for f in rng(10)],1.9,.42); return z
def shot10():
    k=10; z=growth(); table(k,H=lambda f:z[f+PRE],bd=(.46,.20,0)); lights(k,tape=False,bgl=1.5); show(TT,k,lambda f:(V3((.28,-.05,z[f+PRE]+.022+max(0,.10*(1 if 33<f<50 else 0)*sin((f-33)/17*pi)))),Q(0,0,.1),1)); puffs(k,34,(.72,.1,0),14,.55,1.5)
    ved(k,[(0,(-.60,.12,.89)),(10,(-.60,.12,.89)),(30,(-.62,.12,.86)),(36,(-.78,.16,.86)),(50,(-.80,.16,.90))],[(0,.45),(36,.35)],[(0,(.10,0,.1)),(12,(.26,0,.1)),(30,(.20,0,.1)),(37,(-.20,-.08,0)),(52,(-.16,-.05,0))],[(0,(.02,0,-.3)),(14,(.1,0,.1)),(32,(0,0,.1)),(42,(-.26,.05,.15)),(70,(-.34,.05,.15))],
        R=[(0,(-.10,-.20,1.10)),(6,(-.08,-.18,1.18)),(11,(.02,-.10,.92),'i'),(17,(-.02,-.12,1.02)),(22,(.02,-.10,.92),'i'),(32,(.0,-.10,.92)),(38,(-.30,-.20,1.52)),(70,(-.34,-.18,1.50))],Rs='w',Rp=[(0,(0,0,-1)),(36,(0,-1,.2))],Rd=[(0,(.9,-.4,-.1)),(36,(.3,-.1,1))],Rc=[(0,'flat'),(36,'spread')],L=[(0,REST_L),(34,REST_L),(40,(-.46,-.20,.42))],Lp=[(0,(1,.2,0)),(38,(0,-1,.2))],Ld=[(0,(0,-.1,-1)),(38,(-.3,-.1,1))],Lc=[(0,'relax'),(38,'spread')],
        fL=[(0,(-.72,.12,0)),(34,(-.72,.12,0)),(41,(-.95,.16,0))],fR=[(0,(-.46,.10,0)),(38,(-.46,.10,0)),(45,(-.64,.14,0))],face=[(0,'sly'),(34,'shock')],look=[(0,(-.1,.03)),(12,(.35,-.2)),(33,(.35,.1)),(42,(.25,.55))],blink=(24,),hz=(3,3,3,5))
    cam(k,[(0,(-.10,-2.9,.95)),(30,(-.10,-2.95,.80)),(50,(-.05,-3.5,.42)),(70,(-.05,-3.55,.38))],[(0,(-.08,0,1.18)),(30,(-.06,0,1.15)),(48,(-.02,0,1.85)),(70,(.0,0,2.0))],[(0,31),(30,30),(48,23.5),(70,23.5)],fst=8,hz=2.4,hits=((11,.35),(22,.35),(38,1.4)))
def shot11():
    k=11; table(k,H=lambda f:3.05 if f in(-PRE,TI[k]['frames']+4) else 3.05,bd=(.46,.20,0)); lights(k,tape=False,bgl=1.7); tip,rel,LA=0,9,70
    def F(f):
        if f<=rel: return fall(f,tip,rel,LA,3.05,2*pi,drift=.22,y=-.10)
        u=(f-rel)/(68-rel); return V3((.045-.17*u,-.10-.16*u,3.012-.20*u-.46*u*u)),-(.62+4.9*u)
    show(TT,k,lambda f:(lambda q:(q[0],RY(q[1]),1))(F(f)))
    w=spring([0 if f<14 else 1 for f in rng(k)],3,.6)
    for f in rng(k):
        c_,a=F(f); g=max(.001,min(1.05,w[f+PRE])); O['trail'].location=GONE if f<12 else V3((c_.x,-.10,c_.z)); O['trail'].keyframe_insert('location',frame=BASE[k]+f)
        for i,p in enumerate(TR.splines[0].points): an=pi/2+.35-a+5.0*g*i/39; p.co=(.262*cos(an),0,.262*sin(an),1); p.radius=.25+.75*i/39; p.keyframe_insert('co',frame=BASE[k]+f)
        an=pi/2+.35-a+5.0*g; put(AH,BASE[k]+f,GONE if f<12 else V3((c_.x+.262*cos(an),-.10,c_.z+.262*sin(an))),(0,-an,0))
    for o in (AH,O['trail']): o.location=GONE; o.keyframe_insert('location',frame=BASE[k]+TI[k]['frames']+5)
    ved(k,[(0,(-.42,.20,.88))],[(0,.30)],[(0,(-.16,0,0)),(66,(-.06,0,0))],[(0,(-.50,0,.1)),(60,(-.35,0,.1))],L=[(0,(-.30,-.22,1.10))],R=[(0,(-.02,-.22,1.10))],Ls='w',Rs='w',Lp=[(0,(.4,0,1))],Rp=[(0,(-.4,0,1))],Ld=[(0,(.5,-1,0))],Rd=[(0,(-.5,-1,0))],Lc=[(0,'open')],Rc=[(0,'open')],face=[(0,'shock')],look=[(0,(.1,.55)),(60,(.1,.35))],talk=.5)
    show(PT,k,lambda f:(V3((-.16,-.34,1.14)),Q(0,0,0),1))
    ps=[(f,(-.08,-1.95,F(f)[0].z+.10)) for f in range(-PRE,73,3)]; am=[(f,(F(f)[0].x+.02,0,F(f)[0].z+.02)) for f in range(-PRE,73,3)]
    cam(k,ps,am,[(0,35)],fst=3.5,hz=2.6,roll=[(0,.06),(68,-.06)],foc=[(f,V3(F(f)[0])) for f in range(-PRE,73,3)])
def shot12():
    k=12; table(k,H=lambda f:3.05,bd=(.46,.20,0)); lights(k,tape=False,bgl=1.3); LA=13; r0=-PRE
    hz_=[(0,0),(LA,0),(LA+3,-.17,'o'),(LA+10,.02),(LA+16,0),(36,0),(43,.20,'o'),(61,.19)]; dz=spring([tr(hz_,f) for f in rng(k)],5,.6); dx=[tr([(0,0),(36,0),(43,-.06),(61,-.06)],f) for f in rng(k)]
    pc=lambda f:V3((-.18+dx[f-r0],-.32,1.12+dz[f-r0]))
    show(PT,k,lambda f:(pc(f),Q(.10*(f>40),0,0),1))
    def b(f):
        if f<LA: u=(f-(LA-22))/22; return V3((-.18+.02*(1-u),-.32,pc(LA).z+.05+(1-u)*2.1+.6*(1-u)*u)),Q(0,-2*pi*.93-.44*u,.1),1
        g=f-LA; h=.05*math.exp(-g/5)*abs(sin(g*.45)); return pc(f)+V3((0,0,.048+h)),Q(.10*(f>40),0,.1),1
    show(TT,k,b)
    hk=lambda s:[(f,tuple(pc(f)+V3((s*.25,.06,-.015)))) for f in range(-PRE,65,1)]
    ved(k,[(0,(-.40,.20,.87)),(LA,(-.40,.20,.87)),(LA+4,(-.40,.19,.78)),(LA+13,(-.40,.20,.90)),(37,(-.40,.20,.86)),(43,(-.40,.18,.91))],[(0,.22),(36,.05)],[(0,(-.10,0,0)),(LA+4,(.22,0,0)),(LA+13,(.05,0,0)),(43,(-.08,.03,0))],[(0,(-.40,0,.1)),(LA,(-.20,0,.1)),(LA+5,(.30,0,.1)),(30,(.25,0,.1)),(40,(-.08,.10,0))],L=hk(-1),R=hk(1),Ls='w',Rs='w',Lp=[(0,(.5,0,1))],Rp=[(0,(-.5,0,1))],Ld=[(0,(.75,-.7,.1))],Rd=[(0,(-.75,-.7,.1))],Lc=[(0,'hold')],Rc=[(0,'hold')],
        face=[(0,'shock'),(LA,'squeeze'),(LA+6,'shock'),(30,'happy')],look=[(0,(.1,.55)),(LA,(.1,-.3)),(LA+5,(.1,-.5)),(36,(0,.02))],blink=(33,),hz=(4,3.4,3.6,9),Lpo=(-1,.3,-.4),Rpo=(1,.3,-.4))
    puffs(k,LA,(-.18,-.32,1.14),8,.22,.5)
    cam(k,[(0,(-.16,-2.55,1.48)),(36,(-.20,-2.35,1.42)),(61,(-.24,-2.0,1.50))],[(0,(-.28,0,1.50)),(LA+4,(-.28,0,1.36)),(40,(-.32,0,1.52)),(61,(-.34,0,1.54))],[(0,39),(61,41)],fst=4,hits=((LA,.8),))
def shot13():
    k=13; table(k,x=1.15,y=.55,H=lambda f:3.05,props=False); lights(k,tape=False); r0=-PRE
    hk=[(0,(-.34,-.30,.24)),(10,(-.34,-.30,.24)),(20,(-.30,-.40,.36)),(46,(-.30,-.38,.34)),(60,(-.32,-.34,.30))]; hs=spring([tr(hk,f) for f in rng(k)],3.6,.58)
    ved(k,[(0,(-.30,.10,.89)),(40,(-.28,.08,.89)),(60,(-.31,.10,.89))],[(0,.06)],[(0,(.02,.04,0)),(16,(.06,.05,.08)),(42,(-.02,-.05,-.05)),(60,(.05,.03,0))],[(0,(.05,.10,-.1)),(14,(.06,.08,-.28)),(28,(.02,-.06,.05)),(40,(.02,.10,.22)),(47,(.02,-.08,-.20)),(58,(.06,.10,.02))],
        L=hk,Lp=[(0,(.25,-1,.1))],Ld=[(0,(.25,-.05,1))],Lc=[(0,'hold')],R=[(0,(.30,-.10,.02)),(30,(.30,-.16,.08)),(41,(.05,-.24,.34)),(70,(.06,-.24,.33))],Rp=[(0,(-1,.3,0)),(36,(-.2,1,0))],Rd=[(0,(0,-.3,-1)),(36,(-.95,-.1,.25))],Rc=[(0,'relax'),(36,'open')],face=[(0,'warm'),(40,'sly'),(58,'warm')],look=[(0,(-.05,.0)),(12,(-.35,-.15)),(26,(0,.02))],blink=(24,62),Lpo=(-.8,.3,-.9),Rpo=(1,.2,-.5))
    def h(f): Mc,_=LASTP[(k,f)]; return Mc@(hs[f-r0]+V3((.03,-.095,.165))),(Mc.to_3x3().normalized().to_quaternion()@Q(pi/2-.12,0,.10)),1
    show(TT,k,h)
    cam(k,[(0,(-.20,-2.05,1.72)),(77,(-.26,-1.72,1.72))],[(0,(-.40,0,1.60)),(77,(-.38,0,1.62))],[(0,41),(77,42)],fst=2.6,foc=[(0,V3((-.32,-.2,1.6)))])
def shot14():
    k=14; table(k,H=lambda f:3.05,bd=(.46,.20,0)); lights(k,tape=False,bgl=1.5); LA=47; r0=-PRE
    ved(k,[(0,(-.16,-.12,.93)),(10,(-.16,-.12,.89)),(15,(-.16,-.12,1.0)),(22,(-.16,-.12,.90)),(27,(-.16,-.12,1.0)),(34,(-.16,-.12,.89)),(LA,(-.16,-.12,.89)),(LA+2,(-.16,-.12,.82)),(LA+8,(-.16,-.12,.89))],[(0,.5),(30,.5),(38,.0)],[(0,(-.16,0,0)),(32,(-.10,0,0)),(39,(.06,0,0))],[(0,(-.50,0,0)),(30,(-.45,0,0)),(39,(.04,0,0)),(LA+2,(.14,0,0)),(LA+9,(.02,.08,0))],
        R=[(0,(.14,-.10,2.02)),(10,(.14,-.10,1.90)),(15,(.15,-.10,2.10)),(22,(.14,-.10,1.92)),(27,(.15,-.10,2.10)),(33,(.14,-.10,1.98)),(41,(.20,-.16,.92),'i')],Rs='w',Rp=[(0,(.3,-1,0)),(38,(-1,.2,0))],Rd=[(0,(.1,0,1)),(34,(.1,0,1)),(40,(0,-.1,-1))],Rc=[(0,'spread'),(36,'relax')],L=[(0,(-.36,-.05,.02))],sq=[(0,1),(10,.95),(15,1.05),(22,.95),(27,1.05),(34,1),(LA,1),(LA+1,.88),(LA+6,1)],
        face=[(0,'worry'),(34,'deadpan')],look=[(0,(.15,.55)),(33,(.1,.3)),(38,(0,.02)),(LA-4,(0,.02))],blink=(36,LA+1,LA+9),hz=(4,3,3.4,5),Rpo=(1,.4,-.2))
    def b(f):
        p,q=headtop(k,max(-PRE,min(f,TI[k]['frames']+4)),(.02,-.085,.640))
        if f<LA: u=(f-(LA-15))/15; return (V3((.28-.22*ss(8,32,f),-.14,3.072)),Q(0,0,.1),1) if f<32 else (V3((.06+(p.x-.06)*u,-.14+(p.y+.14)*u,3.072+(p.z-3.072)*u*u)),Q(0,-pi*min(1,u*1.05),.1),1)
        d=.05*math.exp(-(f-LA)/4)*abs(sin((f-LA)*.6)); return p+q@V3((0,0,d)),q@Q(.22,0,0)@Q(0,pi+.08,.1),1
    show(TT,k,b)
    cam(k,[(0,(-.30,-4.9,1.35)),(34,(-.26,-4.3,1.45)),(61,(-.20,-3.2,1.62))],[(0,(-.02,0,1.75)),(34,(-.04,0,1.78)),(50,(-.12,0,1.62)),(61,(-.13,0,1.62))],[(0,31),(61,35)],fst=7,hits=((15,.2),(27,.2),(LA,.8)),hz=2.0)
only=os.environ.get('ONLY'); only=[int(x) for x in only.split(',')] if only else ALL
for k in only: globals()[f'shot{k}'](); print('SHOT',k,flush=True)
