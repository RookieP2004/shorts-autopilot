"""Closer to the Sun, but freezing? 14 shots; frame 0 = the start of each line."""
def beachgear(ice=0,sun=True):
    """sunglasses pushed up, towel round the neck, frost on the beard; all belong to Ved"""
    use('ved'); hd_,ch_=O['skin'].parent,O['chest']; L_=[]
    if sun:
        for s_ in(-1,1): L_.append(ball(f'sg{s_}',1,(s_*.083,fy(s_*.083,.150)-.022,.158),'black',hd_,(.068,.016,.046),(-.45,0,s_*.16)))
        L_.append(tube('sgb',[(-.03,fy(0,.16)-.03,.168),(0,fy(0,.17)-.036,.172),(.03,fy(0,.16)-.03,.168)],.009,'black',hd_))
        for s_ in(-1,1): L_.append(tube(f'sgt{s_}',[(s_*.145,fy(s_*.14,.15)-.01,.165),(s_*.20,-.02,.13),(s_*.20,.06,.08)],.009,'black',hd_))
    pts=[(-.125,-.235,.16),(-.145,-.215,.36),(-.135,-.085,.515),(0,.095,.575),(.135,-.085,.515),(.145,-.215,.36),(.125,-.235,.20)]; L_.append(tube('tw',pts,.046,'towel',ch_)); L_[-1].scale=(1,1,1)
    if ice:
        random.seed(4)
        bv=[v.co.copy() for v in (O['beard'].data.shape_keys.key_blocks['Basis'].data if O['beard'].data.shape_keys else O['beard'].data.vertices)]
        for i in range(ice):
            j=i-(ice-1)/2; x=j*.026; v=min((v for v in bv if abs(v.x-x)<.012),key=lambda v:v.z+.35*v.y); bm=bmesh.new(); ln=.105-.013*abs(j)+random.uniform(0,.02); bmesh.ops.create_cone(bm,cap_ends=True,segments=12,radius1=.016,radius2=.001,depth=ln); L_.append(mesh(f'bi{i}',bm,'icec',(v.x,v.y+.006,v.z+.012-ln*.5),hd_,rot=(pi,0,0)))
    if sun:
        G_=_emp('gls',(0,-.185,.155),hd_)
        for o in L_:
            if o.name.startswith('sg'): o.parent=G_; o.matrix_parent_inverse=Matrix.Translation((0,.185,-.155))
    for o in L_: o['hand']=1; o['noink']=1
    return {**{o.name.split('.')[0]:o for o in L_},**({'gls':G_} if sun else {})}
def jit(keys,a,f0,f1,st=2):
    """shivering laid on top of a key track"""
    out=[]; i=0
    for f in range(f0,f1,st): v=tr(keys,f); s_=1 if i%2 else -1; out.append((f,(v[0]+a*.5*s_*noise.noise((f*.3,1,2)),v[1],v[2]+a*s_*(.7+.6*noise.noise((f*.2,3,1)))))); i+=1
    return out
def snowfall(k,n=46,c=(0,0,1.4),r_=(1.9,2.6,2.0),v=(-.055,.0,-.030),s_=.013):
    random.seed(k); me=None
    for i in range(n):
        o=ball(f'sn{i}',1,GONE,'flake',seg=8) if me is None else _link(bpy.data.objects.new(f'sn{i}',me)); me=o.data; o['noink']=1; p0=Vector([random.uniform(-q,q) for q in r_]); z_=s_*random.uniform(.6,1.5)
        def fn(f,p0=p0,i=i,z_=z_): p=p0+Vector(v)*f+Vector((.05*sin(f*.1+i),0,.04*cos(f*.13+i*2))); p=Vector([((p[q]+r_[q])%(2*r_[q]))-r_[q] for q in range(3)]); return Vector(c)+p,None,z_
        show(o,k,fn)
def pennant(k): 
    for f in rng(k): put(W['pennant'],BASE[k]+f,None,(.12*sin(f*.55),.10*sin(f*.4+1),.5+.30*sin(f*.33)))
SIT=dict(fL=[(0,(-.17,-.74,.02))],fR=[(0,(.17,-.78,.02))],fyaw=[(0,0)])
FACE['bliss']=((-.004,.014,.012),(-.004,.014,.012),.97,.75,2.1); FACE['happy']=((.002,.020,.018),(.002,.020,.018),.12,.62,2.1)
def s0(k):
    beachgear(); pennant(k); W['umb'].location=(-1.5,1.1,0); W['sun'].location=(-17,165,82); W['sunhalo'].location=(-17.1,166,82.3)
    act('ved',k,[(0,(0,-.02,.53)),(20,(0,-.02,.55))],yaw=[(0,0)],ch=[(0,(-.50,0,0)),(10,(-.62,0,.04)),(34,(-.50,.02,-.03))],hd=[(0,(.30,0,.15)),(10,(.06,.06,.0)),(26,(.34,-.06,-.12)),(44,(.36,.06,-.05))],
        L=[(0,(-.42,-.30,.30)),(13,(-.52,-.16,.74)),(40,(-.56,-.18,.66))],R=[(0,(.42,-.30,.30)),(15,(.52,-.16,.76)),(40,(.58,-.18,.64))],Lp=[(0,(0,-1,.3))],Rp=[(0,(0,-1,.3))],Lc=[(0,'relax'),(8,'spread')],Rc=[(0,'relax'),(8,'spread')],face=[(-14,'bliss'),(26,'happy')],look=[(0,(0,.1)),(22,(.05,0))],**SIT)
    cam(k,[(0,(1.0,-3.2,.66)),(53,(.36,-2.55,.90))],[(0,(.14,.2,1.42)),(53,(.06,.1,1.36))],[(0,31),(53,33)],foc=[(0,V3((0,-.1,1.2)))],fst=6,roll=[(0,.05),(53,0)])
def s1(k):
    beachgear(7); snowfall(k); pennant(k); W['umb'].location=(-.95,.75,0); hug=lambda s_:jit([(0,(s_*-.10,-.27,.33))],.016,-14,62)
    act('ved',k,[(0,(0,-.02,.53))],ch=jit([(0,(-.28,0,0)),(28,(-.22,0,0))],.05,-14,62),hd=jit([(0,(.28,0,.30)),(24,(.28,.04,.26)),(30,(.20,0,0)),(56,(.20,.05,0))],.06,-14,62),L=hug(-1),R=[(f,(x[0],x[1]-.03,x[2]+.09)) for f,x in hug(1)],Lp=[(0,(.2,1,0))],Rp=[(0,(-.2,1,0))],Ld=[(0,(1,-.1,.35))],Rd=[(0,(-1,-.1,.35))],Lc=[(0,'hold')],Rc=[(0,'hold')],Lpo=(-1,-.3,-.8),Rpo=(1,-.3,-.8),face=[(0,'worry'),(34,'shock'),(44,'worry')],look=[(0,(.5,.05)),(26,(0,.02))],blink=(25,),hz=(6,8,8,8),**SIT)
    act('tenzin',k,[(0,(.78,.62,.885))],yaw=[(0,-.35)],ch=[(0,(.04,0,0))],hd=[(0,(.30,0,-.25)),(20,(.30,.05,-.28)),(36,(.02,0,.25))],L=[(0,(-.30,-.06,.0))],R=[(0,(.08,-.30,.30))],Rp=[(0,(-1,0,.2))],Rc=[(0,'grip')],face=[(0,'suspect'),(34,'deadpan')],look=[(0,(-.35,-.35)),(34,(0,0))],blink=(33,50))
    cam(k,[(0,(-.42,-2.35,1.22)),(56,(-.24,-1.85,1.30))],[(0,(.14,0,1.24)),(56,(.13,0,1.25))],[(0,37),(56,39)],foc=[(0,V3((0,-.15,1.3)))],fst=4,amp=1.3)
def s2(k):
    beachgear(); pennant(k); snowfall(k,60,(1,-6,2),(5,8,4),(-.12,0,-.03),.035); W['umb'].location=(-.95,.75,0)
    act('ved',k,[(0,(0,-.02,.53))],ch=[(0,(-.25,0,0))],hd=jit([(0,(.2,0,0))],.05,-14,133),L=jit([(0,(-.10,-.27,.33))],.02,-14,133),R=jit([(0,(.10,-.30,.42))],.02,-14,133),Ld=[(0,(1,-.1,.35))],Rd=[(0,(-1,-.1,.35))],Lpo=(-1,-.3,-.8),Rpo=(1,-.3,-.8),face=[(0,'worry')],hz=(6,8,8,8),**SIT)
    act('tenzin',k,[(0,(.78,.62,.885))],yaw=[(0,-.2)],L=[(0,(-.30,-.06,.0))],R=[(0,(.08,-.30,.30)),(50,(.08,-.30,.30)),(64,(.42,-.06,.90)),(96,(.40,-.06,.88))],Rc=[(0,'open')],face=[(0,'deadpan')])
    g0=62
    for f in rng(k):
        u=max(0,f-g0); sh=.05*sin(f*1.7)*min(1,max(0,f-36)/20); put(W['umb'],BASE[k]+f,(-.95+.0024*u*u+.01*u,.75+.01*u,.0042*u**1.75),(.10+sh+.030*u,-.16+sh*1.4+.045*u,.2+.03*u))
    cam(k,[(0,(1.3,-4.4,1.6)),(44,(2.2,-7.0,2.4)),(132,(7.5,-21,7.0),'l')],[(0,(.1,.2,1.2)),(44,(.15,.4,1.1)),(90,(.6,1,1.4)),(132,(1.4,2,1.6))],[(0,34),(132,37)],foc=[(0,V3((0,0,1)))],fst=16,hz=1.6)
def s3(k):
    u=V3((0,0,9)); e=V3((0,0,-8.2))
    for n in('sun','sunhalo',*[f'ray{i}' for i in range(14)]):
        o=W[n]; 
        for f in rng(k): a=f*.012; put(o,BASE[k]+f,u+(V3((0,1.6,0)) if n=='sunhalo' else V3()),(0,a if 'ray' in n else 0,0),1+.02*sin(f*.25) if n=='sunhalo' else 1)
    for f in rng(k): put(W['earth'],BASE[k]+f,e,(.25,0,f*.018),1.55*(.3+.7*min(1,max(0,(f-34)/12))+.10*math.exp(-max(0,f-46)/5)*sin(max(0,f-46)*.9)))
    for i in range(46): z=4.0-i*.225; t=6+i*.95; show(W[f'dot{i}'],k,lambda f,z=z,t=t:None if f<t else (V3((0,-.3,z)),None,1.35 if f<t+4 else 1))
    cam(k,[(0,(-2.2,-20,10)),(14,(-1.6,-19,8.5)),(50,(0,-20,-5.5)),(87,(0,-27,-.2))],[(0,(0,0,8.4)),(14,(0,0,7.5)),(50,(0,0,-5.6)),(87,(0,0,-.2))],[(0,34),(50,40),(87,36)],fst=16,hz=2.2,amp=3,roll=[(0,-.10),(40,.05),(87,0)])
def tiny(k):
    for n in('sun','sunhalo',*[f'ray{i}' for i in range(14)]): o=W[n]; o.location=(5.5,38,20); o.scale=(.62,)*3; o.keyframe_insert('location',frame=1)
    for i in range(46): W[f'dot{i}'].location=(0,0,-900)
    W['globe'].rotation_euler=(1.25,0,.6); W['earth'].location=(0,0,-6.0); W['earth'].scale=(6,6,6); W['earth'].rotation_euler=(.0,0,2.2)
def s4(k):
    tiny(k); beachgear(sun=False); tp=box('tape',(.075,.012,1),(0,0,-9),'curtain',None,.003); tp['hand']=1; top=V3((.42,-.02,1.12)); W['earth'].location=(.42,0,-6.14)
    act('ved',k,[(0,(-.34,.06,.60)),(44,(-.34,.06,.60)),(58,(-.38,.06,.88))],yaw=[(0,.55)],ch=[(0,(.55,0,.1)),(42,(.50,0,.1)),(58,(.02,0,0))],hd=[(0,(.10,0,.2)),(40,(.05,.1,.15)),(58,(-.30,0,.15)),(74,(-.1,0,-.45))],
        R=[(0,(.28,-.10,1.00)),(36,(.33,-.10,1.00)),(60,(.33,-.10,1.48))],Rs='w',Rp=[(0,(-.3,1,0))],Rc=[(0,'grip')],L=[(0,(.10,-.32,.92)),(44,(.08,-.32,.92)),(60,(-.72,-.1,.95))],Ls='w',Lp=[(0,(.5,.6,-.4))],Lc=[(0,'point'),(56,'open')],fL=[(0,(-.46,.02,-.04))],fR=[(0,(-.20,.16,-.03))],fyaw=[(0,.4)],face=[(0,'suspect'),(56,'worry'),(76,'deadpan')],look=[(0,(.35,-.3)),(54,(.3,.5)),(74,(0,0))],blink=(54,80))
    show(tp,k,lambda f:(lambda h:(V3((.40,-.10,.60+(h-.60)/2)),None,(1,1,max(.02,h-.60))))(tr([(0,1.02),(36,1.02),(60,1.50)],f)))
    cam(k,[(0,(.95,-2.5,1.25)),(46,(.75,-2.9,1.35)),(97,(.2,-4.6,1.75))],[(0,(.15,0,.95)),(46,(.10,0,1.1)),(97,(.12,0,1.45))],[(0,38),(97,35)],foc=[(0,V3((0,0,1.1)))],fst=6)
def s5(k):
    tiny(k); beachgear(sun=False)
    act('ved',k,[(0,(0,0,.885))],yaw=[(0,.05)],ch=[(0,(.02,0,0)),(18,(.06,0,0))],hd=[(0,(.06,.06,.05)),(18,(.10,-.10,0))],R=[(0,(.24,-.36,.36)),(8,(.20,-.47,.62)),(30,(.20,-.47,.63))],Rp=[(0,(-.6,-.6,.1))],Rd=[(0,(-.35,-.2,1))],Rc=[(0,'hold'),(4,'grip')],face=[(0,'suspect'),(14,'deadpan')],look=[(0,(.35,0)),(13,(0,0))],blink=(13,34))
    cam(k,[(0,(.12,-2.0,1.58)),(43,(.06,-1.62,1.56))],[(0,(.04,0,1.50)),(43,(.04,0,1.52))],[(0,40),(43,43)],fst=4,roll=[(0,-.06),(43,.03)],hits=((8,.5),))
def photons(k,n=70,sp_=.23,gate=0):
    random.seed(11)
    for i in range(n):
        x,y=random.uniform(-2.2,2.2),random.uniform(-2.2,7); ph=random.uniform(0,34)
        def fn(f,x=x,y=y,ph=ph):
            u=(f+40+ph)%34; z=7.2-sp_*u; 
            if z<.03: return None
            return V3((x+.16*z,y+.10*z,z)),RY(.16),(.55,.55,2.6)
        show(W[f'ph{i}'],k,fn)
def s6(k):
    photons(k); use('ved')
    act('ved',k,[(0,(.05,.30,.885))],yaw=[(0,-.25),(40,.1)],ch=[(0,(-.16,0,0)),(40,(.04,0,0)),(56,(.10,0,.1))],hd=[(0,(-.42,0,.1)),(30,(-.30,.05,-.1)),(46,(.02,0,0)),(64,(.28,0,-.1))],R=[(0,(.44,-.18,.78)),(28,(.42,-.22,.72)),(50,(.38,-.40,.42)),(64,(.34,-.40,.10))],Rp=[(0,(0,0,1)),(40,(0,-.3,1)),(60,(0,0,-1))],Rc=[(0,'open')],L=[(0,(-.33,-.08,.02))],face=[(0,'warm'),(44,'happy')],look=[(0,(0,.5)),(44,(0,0)),(60,(.1,-.4))],blink=(40,))
    walk('lin',k,(-1.35,2.6),(1.55,2.2),-14,78); walk('samir',k,(1.2,5.2),(-1.1,3.4),-14,90)
    act('maya',k,[(0,(-1.95,-.1,.885))],yaw=[(0,1.0)],hd=[(0,(.2,0,-.2)),(30,(0,0,-.2))],L=[(0,(-.26,-.30,.20))],R=[(0,(.28,-.30,.18))],face=[(0,'warm')])
    cam(k,[(0,(.5,-3.9,.75)),(40,(.25,-3.7,1.15)),(78,(-.15,-3.2,1.55))],[(0,(-.1,3,5.0)),(36,(0,1.2,1.75)),(78,(0,.5,1.25))],[(0,27),(40,31),(78,33)],foc=[(0,V3((.05,.3,1.4)))],fst=7,hz=2.3)
def s7(k):
    random.seed(6); hp=[]
    for m_ in mats(list(W.values())): n=m_.name.split('|')[-1].split('.')[0]; m_['heat']={'land':.86,'dash':1,'walkway':.80,'hot':1.05,'stripeB':.55,'leaf':.30}.get(n,.42)
    for i in range(46):
        x,y=random.uniform(-1.9,1.9),random.uniform(-1.4,6); t=random.uniform(18,80); s_=random.uniform(.7,1.5)
        show(W[f'ht{i}'],k,lambda f,x=x,y=y,t=t,s_=s_:None if f<t else (V3((x+.18*sin((f-t)*.12+x*5),y,-.05+.052*(f-t))),None,s_*min(1,(f-t)/6)*max(.01,1-(f-t)/75)))
    photons(k,70,.26); B_=18; fl=[(0,(-.11,0,0)),(20,(-.11,0,0)),(25,(-.15,0,.30),'o'),(32,(-.13,0,.0),'i'),(44,(-.13,0,0)),(49,(-.16,0,.32),'o'),(56,(-.12,0,0),'i'),(68,(-.12,0,0)),(73,(-.15,0,.30),'o'),(80,(-.12,0,0),'i')]; fr=[(0,(.11,0,0)),(32,(.11,0,0)),(37,(.15,0,.32),'o'),(44,(.13,0,0),'i'),(56,(.13,0,0)),(61,(.16,0,.31),'o'),(68,(.12,0,0),'i')]
    hip=[(0,(0,0,.885)),(16,(0,0,.86))]+[q for i in range(5) for q in((20+i*12,(0,0,.87)),(26+i*12,((.05 if i%2==0 else -.05),0,.925)))]
    act('ved',k,hip,ch=[(0,(.25,0,0)),(18,(.1,0,0))]+[(24+i*12,(.06,(.10 if i%2 else -.10),0)) for i in range(5)],hd=[(0,(.35,0,0)),(16,(.38,0,0)),(24,(.05,.08,.1)),(40,(.15,-.08,-.1)),(60,(-.05,.08,0))],L=[(0,(-.34,-.14,.10)),(18,(-.34,-.14,.10)),(25,(-.56,-.14,.50)),(37,(-.50,-.18,.40)),(49,(-.58,-.14,.52)),(61,(-.50,-.18,.40)),(73,(-.56,-.14,.5))],R=[(0,(.34,-.14,.10)),(18,(.34,-.14,.10)),(25,(.50,-.18,.42)),(37,(.58,-.14,.54)),(49,(.50,-.18,.42)),(61,(.58,-.14,.52)),(73,(.5,-.18,.42))],Lc=[(0,'relax'),(20,'spread')],Rc=[(0,'relax'),(20,'spread')],fL=fl,fR=fr,fyaw=[(0,0)],face=[(0,'suspect'),(20,'shock'),(52,'worry'),(66,'happy')],look=[(0,(0,-.5)),(22,(0,0)),(40,(.2,-.4)),(56,(0,0))],blink=(18,55),hz=(4.5,3,3.5,4))
    walk('samir',k,(1.5,3.4),(-1.2,2.5),-14,92); act('lin',k,[(0,(1.45,1.4,.885))],yaw=[(0,-.6)],L=[(0,(-.3,-.1,0))],R=[(0,(.30,-.30,.72))],Rc=[(0,'flat')],face=[(0,'worry')])
    cam(k,[(0,(.5,-2.9,.34)),(50,(-.2,-3.3,.52)),(92,(-.45,-4.1,1.5))],[(0,(0,0,.55)),(26,(0,0,1.05)),(92,(0,.5,1.45))],[(0,30),(92,30)],foc=[(0,V3((0,0,1)))],fst=8,hits=((24,.4),(44,.3)))
PK=dict(ved=(0,-.50,.0),maya=(-.56,-.20,.5),samir=(.57,-.22,-.5),otto=(-.60,.52,.3),ada=(.02,.42,0),lin=(.62,.62,-.3),tenzin=(-.20,1.12,.1))
SQL=dict(L=[(0,(-.17,-.24,.34))],R=[(0,(.17,-.24,.34))],Lp=[(0,(0,-1,0))],Rp=[(0,(0,-1,0))],Ld=[(0,(.1,0,1))],Rd=[(0,(-.1,0,1))],Lpo=(-.1,.2,-1),Rpo=(.1,.2,-1))
def s8(k):
    J=(20,48,78)
    for i,(n,(x,y,yw)) in enumerate(PK.items()):
        bp=[(0,(x,y,.885))]+[q for j,t in enumerate(J) for q in((t,(x,y,.885)),(t+4,(x*.90+.05*(1 if j%2 else -1),y-.02,.84+.11*((i+j)%2))),(t+12,(x,y,.885)))]
        kw=dict(yaw=[(0,yw)],ch=[(0,(.02,0,0))]+[(t+5,(.04,.10*(1 if (i+j)%2 else -1),0)) for j,t in enumerate(J)],hd=[(0,(0,-.12*(x>0)+.12*(x<0),0))]+[(t+6,(0,.16*(1 if (i+j)%2 else -1),.2*(1 if i%2 else -1))) for j,t in enumerate(J)],face=[(0,'worry' if i%2 else 'squeeze'),(48,'squeeze' if i%3==0 else 'suspect'),(84,'worry')],blink=(15+i*7,60+i*3),sq=[(0,.985)]+[q for t in J for q in((t,.985),(t+4,1.03),(t+12,.985))],**SQL)
        if n=='ved': kw.update(face=[(0,'worry'),(22,'squeeze'),(34,'deadpan'),(50,'squeeze'),(60,'deadpan')],hd=[(0,(0,0,0)),(24,(0,.14,.1)),(50,(.02,-.16,-.1)),(66,(.06,-.05,0))],look=[(0,(-.4,0)),(20,(.4,0)),(34,(0,0))])
        act(n,k,bp,**kw)
    for f in rng(k): put(W['needle'],BASE[k]+f,None,(0,-1.2+.03*sin(f*1.3),0))
    for n,s_ in(('wallL',-1),('wallR',1)):
        for f in rng(k): put(W[n],BASE[k]+f,(s_*(.98+sum(.035*math.exp(-(f-t-4)/5)*sin((f-t-4)*.9) for t in J if f>=t+4)),0,0))
    cam(k,[(0,(.35,-4.7,2.7)),(107,(-.10,-3.55,2.4))],[(0,(0,0,1.62)),(107,(0,0,1.42))],[(0,37),(107,39)],foc=[(0,V3((0,-.5,1.4)))],fst=9,hits=tuple((t+4,.7) for t in J))
def s9(k):
    to=dict(ved=(0,-.60),maya=(-1.05,-.35),samir=(1.05,-.30),otto=(-1.75,.55),ada=(-.45,.75),lin=(1.75,.60),tenzin=(.62,1.0)); t0=14
    for i,(n,(x,y,yw)) in enumerate(PK.items()):
        X,Y=to[n]; m=V3(((x+X)/2,(y+Y)/2,0)); sd=.11; f1=t0+2+i; kw=dict(SQL); c_,s_=cos(yw),sin(yw)
        kw.update(yaw=[(0,yw),(40,yw*.3)],L=[(0,(-.17,-.24,.34)),(t0+6,(-.17,-.24,.34)),(t0+22,(-.62,-.10,.52)),(t0+42,(-.60,-.10,.42)),(t0+56,(-.34,-.08,.02))],R=[(0,(.17,-.24,.34)),(t0+8,(.17,-.24,.34)),(t0+24,(.62,-.10,.52)),(t0+44,(.60,-.10,.42)),(t0+58,(.34,-.08,.02))],Lpo=(-.8,.5,-.5),Rpo=(.8,.5,-.5),Ld=None,Rd=None,Lc=[(0,'relax'),(t0+10,'spread'),(t0+50,'relax')],Rc=[(0,'relax'),(t0+10,'spread'),(t0+50,'relax')],ch=[(0,(.05,0,0)),(t0+22,(-.20,0,0)),(t0+40,(.06,0,0))],hd=[(0,(0,0,0)),(t0+20,(-.22,0,0)),(t0+44,(.12,0,0)),(t0+60,(.02,.06,0))],face=[(0,'squeeze'),(t0+6,'shock'),(t0+20,'happy')],blink=(t0+5,60+i*2),
            fL=[(0,(x-sd,y,0)),(f1,(x-sd,y,0)),(f1+9,((x+X)/2-sd,(y+Y)/2,0)),(f1+18,((x+X)/2-sd,(y+Y)/2,0)),(f1+27,(X-sd,Y,0))],fR=[(0,(x+sd,y,0)),(f1+9,(x+sd,y,0)),(f1+18,(X+sd,Y,0))],fyaw=[(0,yw*.5)])
        act(n,k,[(0,(x,y,.885)),(f1,(x,y,.87)),(f1+26,(X,Y,.885))],**kw)
    g=lambda f:tr([(0,0),(t0-4,0),(t0+34,1)],f)
    for f in rng(k):
        put(W['needle'],BASE[k]+f,None,(0,-1.2+2.3*g(f)+.02*sin(f*1.3),0))
        for n,s_ in(('wallL',-1),('wallR',1)): put(W[n],BASE[k]+f,(s_*(.98+1.45*g(f)),0,0))
    cam(k,[(0,(-.10,-3.55,2.4)),(t0,(-.1,-3.7,2.4)),(82,(.25,-7.5,2.4))],[(0,(0,0,1.42)),(82,(0,.3,1.50))],[(0,39),(t0,38),(82,33)],foc=[(0,V3((0,-.5,1.4)))],fst=9)
def clearbubble(k):
    m=W['bub'].data.materials[0]; s=NT(m,'Teal'); f=s.facing(.35); a=s.n('ShaderNodeBsdfTransparent'); b=s.n('ShaderNodeBsdfGlossy',Roughness=.05); b.inputs[0].default_value=(.85,.95,1,1); e=s.n('ShaderNodeEmission',Strength=.5); e.inputs[0].default_value=(.75,.92,1,1); q=s.n('ShaderNodeAddShader'); s.l(b.outputs[0],q.inputs[0]); s.l(e.outputs[0],q.inputs[1]); x=s.n('ShaderNodeMixShader'); s.l(s.ma('ADD',.07,s.ma('MULTIPLY',s.ma('POWER',f,2.2),.75)),x.inputs[0]); s.l(a.outputs[0],x.inputs[1]); s.l(q.outputs[0],x.inputs[2]); s.l(x.outputs[0],s.out.inputs[0]); W['bub'].visible_shadow=False
def s10(k):
    ps=lambda f:tr([(0,(.62,-.6,1.02)),(14,(.66,-.6,1.15)),(109,(.35,-.6,8.6))],f); rs=lambda f:tr([(0,.46),(14,.48),(109,1.55)],f); random.seed(4); hot=lambda f:1-ss(.25,.85,(f-10)/95)
    for f in rng(k): w_=1+.03*sin(f*.4); put(W['bub'],BASE[k]+f,ps(f),(0,0,f*.02),(rs(f)*w_,rs(f)*w_,rs(f)/w_))
    for i in range(26):
        d=V3([random.gauss(0,1) for _ in range(3)]).normalized()*random.uniform(.25,.78); ph=random.uniform(0,9)
        def pos(f,d=d,ph=ph,i=i): h_=hot(f); a=sum(.05+.55*hot(q) for q in range(0,max(0,int(f)),3))*1.1; return ps(f)+(Euler((a*.9+ph,a*(1 if i%2 else -1)*.7,a*.5+ph)).to_matrix()@d)*rs(f)*.95
        show(W[f'mo{i}'],k,lambda f,pos=pos:None if hot(f)<.03 else (pos(f),None,.95*(hot(f)**.5))); show(W[f'mc{i}'],k,lambda f,pos=pos:None if hot(f)>.97 else (pos(f),None,1.05*(1-hot(f))**.5))
    act('ved',k,[(0,(-.42,-.2,.885))],yaw=[(0,.7)],ch=[(0,(.04,0,0)),(20,(-.10,0,0)),(50,(-.22,0,0))],hd=[(0,(.02,0,.2)),(20,(-.25,0,.2)),(50,(-.55,0,.15))],R=[(0,(.10,-.50,.24)),(12,(.10,-.52,.30)),(26,(.12,-.48,.62)),(60,(.34,-.30,.86))],Rp=[(0,(0,0,1))],Rc=[(0,'open')],L=[(0,(-.18,-.48,.18)),(20,(-.16,-.46,.44)),(40,(-.33,-.05,0))],Lp=[(0,(.3,0,1))],Lc=[(0,'open')],face=[(0,'warm'),(20,'happy')],look=[(0,(.2,.0)),(20,(.1,.5))],blink=(12,))
    cam(k,[(0,(-.25,-4.3,1.35)),(24,(-.1,-5.0,1.7)),(109,(1.3,-9.2,6.6))],[(0,(.12,0,1.28)),(24,(.25,0,1.7)),(109,(.55,1,7.9))],[(0,37),(109,34)],foc=[(0,V3((.3,-.5,1.2))),(109,V3((.35,-.6,8.6)))],fst=8,hz=2.4)
def redmerc(k):
    for o in (W['mer'],W['tb']):
        m=bpy.data.materials.new('mred'); s=NT(m,'Red'); s.emi((.95,.06,.03,1),1.0); o.data.materials.clear(); o.data.materials.append(m)
    for i in range(11):
        m=bpy.data.materials.new('tw'); s=NT(m,'Red'); s.emi((1,1,1,1),1.0); W[f'tk{i}'].data.materials.clear(); W[f'tk{i}'].data.materials.append(m)
def s11(k):
    T=[10,24,38,52,66,80]; lv=spring([9.3-1.15*sum(1 for t in T if f>=t) for f in rng(k)],3.2,.42); r0=rng(k)[0]
    for f in rng(k): put(W['merch'],BASE[k]+f,None,None,(1,1,max(.3,lv[f-r0])))
    act('ved',k,[(0,(-.35,-.2,.885))],yaw=[(0,-.5)],ch=[(0,(-.10,0,0)),(60,(-.05,0,0))],hd=[(0,(-.55,0,-.1)),(50,(-.30,0,-.1)),(74,(.0,0,.4))],L=[(0,(-.50,-.18,.84)),(40,(-.50,-.24,.66)),(70,(-.50,-.22,.38))],Lc=[(0,'point')],R=[(0,(.32,-.05,0))],face=[(0,'shock'),(40,'worry'),(76,'deadpan')],look=[(0,(0,.5)),(72,(0,0))],blink=(36,73),talk=1)
    cam(k,[(0,(.9,-6.8,2.0)),(100,(1.0,-11.5,5.6))],[(0,(-.5,1,3.2)),(40,(-.1,1.5,4.6)),(100,(.45,2,5.3))],[(0,30),(100,31)],foc=[(0,V3((-.5,1,2)))],fst=14,hits=tuple((t,.25) for t in T),hz=1.8)
def s12(k):
    beachgear(5); snowfall(k); pennant(k); [setattr(W[n],'location',(0,0,-60)) for n in('chair','umb')]
    act('ved',k,[(0,(-.10,-.15,.885))],yaw=[(0,.35),(44,.1)],ch=[(0,(-.08,0,.1)),(30,(-.04,0,0)),(50,(.16,0,0))],hd=jit([(0,(-.25,0,.45)),(26,(-.20,0,.35)),(38,(.05,0,0)),(54,(.10,.1,-.1))],.03,-14,86),R=[(0,(.40,-.12,.98)),(28,(.40,-.14,.95)),(42,(.42,-.28,.60)),(54,(.46,-.34,.22))],Rc=[(0,'point')],Rd=[(0,(.35,.3,1)),(34,(.35,.1,1)),(50,(.3,-.8,-.6))],L=[(0,(-.18,-.24,.10))],Lp=[(0,(0,1,0))],Lc=[(0,'hold')],face=[(0,'happy'),(30,'suspect'),(46,'worry')],look=[(0,(.4,.45)),(34,(0,0)),(54,(.2,-.45))],blink=(33,60),hz=(4,4,7,4.5))
    act('tenzin',k,[(0,(.80,.45,.885))],yaw=[(0,-.25)],hd=[(0,(.02,0,-.3)),(40,(.04,0,-.3))]+[(44+i*6,(.05,0,-.3+(.22 if i%2 else -.10))) for i in range(6)],L=[(0,(-.10,-.24,.22))],R=[(0,(.10,-.24,.26))],Ld=[(0,(1,0,.1))],Rd=[(0,(-1,0,.1))],Lpo=(-1,-.1,-.7),Rpo=(1,-.1,-.7),face=[(0,'deadpan')],look=[(0,(-.35,0))],blink=(30,))
    cam(k,[(0,(-1.0,-3.7,.95)),(80,(-.45,-3.0,1.45))],[(0,(.25,0,1.62)),(40,(.25,0,1.5)),(80,(.22,0,1.42))],[(0,33),(80,35)],foc=[(0,V3((0,-.2,1.4)))],fst=6,roll=[(0,.05),(80,-.02)])
def s13(k):
    g=beachgear(7); snowfall(k); pennant(k); [setattr(W[n],'location',(0,0,-60)) for n in('chair','umb')]; t=47
    act('ved',k,[(0,(-.10,-.15,.885))],ch=jit([(0,(.06,0,0)),(20,(.04,0,0))],.03,-14,96),hd=jit([(0,(.14,.06,.1)),(18,(.08,-.06,0)),(t,(.08,-.06,0)),(t+3,(.20,-.04,0)),(t+12,(.07,-.04,0))],.035,-14,96),L=[(0,(-.10,-.27,.33))],R=[(0,(.10,-.30,.42))],Ld=[(0,(1,-.1,.35))],Rd=[(0,(-1,-.1,.35))],Lc=[(0,'hold')],Rc=[(0,'hold')],Lpo=(-1,-.3,-.8),Rpo=(1,-.3,-.8),face=[(0,'worry'),(22,'deadpan')],look=[(0,(0,-.2)),(16,(0,0))],blink=(20,42),hz=(6,7,7,8))
    act('tenzin',k,[(0,(.62,.35,.885))],yaw=[(0,-.35)],hd=[(0,(.04,0,-.4)),(t+6,(.10,.10,-.45))],L=[(0,(-.30,-.06,0)),(14,(-.30,-.06,0)),(26,(-.52,-.22,.44))],Lc=[(0,'flat')],Lp=[(0,(0,0,-1))],R=[(0,(.31,-.05,0))],face=[(0,'deadpan'),(t+4,'suspect')],look=[(0,(-.35,0)),(t+4,(-.45,.0))],blink=(36,))
    gl=g['gls']; dz=spring([0 if f<t else 1 for f in rng(k)],5.2,.38); r0=rng(k)[0]
    for f in rng(k): u=dz[f-r0]; put(gl,BASE[k]+f,(0,-.185-.066*u,.155-.140*u),(.42*u+.05*(u-1)*(f>=t),0,.05*u))
    cam(k,[(0,(.05,-2.6,1.50)),(30,(.08,-2.2,1.50)),(88,(.10,-1.85,1.47))],[(0,(.12,0,1.48)),(62,(.10,0,1.42))],[(0,36),(62,37)],foc=[(0,V3((-.1,-.25,1.5)))],fst=5,amp=1.2)
SHOTS={0:dict(place='summit',cast=('ved',),go=s0,lights=['Daylight','Sunset']),1:dict(place='summit',cast=('ved','tenzin'),go=s1,lights=['Overcast','Daylight','Reflected']),2:dict(place='summit',cast=('ved','tenzin'),go=s2,lights=['Daylight'],wl=2),
 3:dict(place='space',go=s3,lights=['Studio','Daylight'],lc=(0,0,-6),lz=3),4:dict(place='space',cast=('ved',),go=s4,lights=['Studio','Daylight','Reflected']),5:dict(place='space',cast=('ved',),go=s5,lights=['Studio','Daylight'],cl=.55),
 6:dict(place='street',cast=('ved','lin','samir','maya'),go=s6,lights=['Daylight']),7:dict(place='street',cast=('ved','lin','samir'),go=s7,lights=['Daylight','Sunset']),
 8:dict(place='elevator',cast=tuple(PK),go=s8,lights=['Studio','Reflected'],sun=.55,lc=(0,-.6,1.5)),9:dict(place='elevator',cast=tuple(PK),go=s9,lights=['Studio','Reflected'],sun=.55,lc=(0,-.6,1.5)),
 10:dict(place='section',cast=('ved',),go=s10,lights=['Daylight','Transmitted'],after=clearbubble),11:dict(place='section',cast=('ved',),go=s11,lights=['Daylight','Studio'],wl=2,after=redmerc),12:dict(place='summit',cast=('ved','tenzin'),go=s12,lights=['Sunset','Daylight']),13:dict(place='summit',cast=('ved','tenzin'),go=s13,lights=['Daylight','Overcast'])}
