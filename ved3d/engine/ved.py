# One cast member from SPEC (Ved = his v9 model sheet; the townspeople are variants of the same sculpt). +x = viewer's right (his left), -y = front.
from mathutils.bvhtree import BVHTree
ss=lambda a,b,x:(lambda k:k*k*(3-2*k))(max(0,min(1,(x-a)/(b-a))))
_T=bmesh.new(); bmesh.ops.create_uvsphere(_T,u_segments=28,v_segments=16,radius=1); _T.verts.index_update(); TV=[q.co.copy() for q in _T.verts]; TF=[[q.index for q in fc_.verts] for fc_ in _T.faces]; _T.free()
def solid(n,parts,vox=0,smooth=0):
    """many balls in one mesh (fused later by the voxel remesh)"""
    vs=[];fs=[]
    for c,r,sc in parts:
        o=len(vs); vs+=[(c[0]+q.x*r*sc[0],c[1]+q.y*r*sc[1],c[2]+q.z*r*sc[2]) for q in TV]; fs+=[[o+k for k in q] for q in TF]
    me=bpy.data.meshes.new(n); me.from_pydata(vs,[],fs); bm=bmesh.new(); bm.from_mesh(me); return bm
def fuse(n,bm,vox,smooth):
    me=bpy.data.meshes.new(n); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new(n,me); S.collection.objects.link(o)
    m=o.modifiers.new('r','REMESH'); m.mode='VOXEL'; m.voxel_size=vox; m=o.modifiers.new('s','SMOOTH'); m.iterations=smooth; m.factor=.5
    dg=bpy.context.evaluated_depsgraph_get(); r=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o); return r
V=_emp('V',(0,0,0),None); hips=_emp('hips',(0,0,.90),None); chest=_emp('chest',(0,0,0),hips); head=_emp('head',(0,0,.64),chest); HC=_emp('HC',(0,-.030,.262),head); HC.scale=(1.12,)*3
# ---- skull: one stretched ball with a narrower jaw, then nose and ears fused in
bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=6,radius=1)
for v in bm.verts:
    d=v.co.copy(); x,y,z=d; jaw=ss(.05,-.95,z)
    px=.196*x*(1-.30*jaw); py=.212*y*(1-.10*jaw)-.022*jaw*(1 if y<0 else .2); pz=.272*z
    sq=1+.07*(abs(x)*abs(z)+abs(x)*abs(y)); px*=sq; pz*=1+.04*abs(x)*jaw
    if y<0:
        for s in (-1,1):
            e=((px-s*.080)**2/.050**2+(pz-.030)**2/.034**2); py+=.026*math.exp(-e)                     # eye sockets
            e=((px-s*.115)**2/.05**2+(pz+.045)**2/.035**2); py-=.008*math.exp(-e)                      # cheekbones
        py-=.010*math.exp(-((pz-.088)/.022)**2)*math.exp(-(px/.13)**4)                                 # brow ridge
        py-=.014*math.exp(-((pz+.225)/.04)**2-(px/.05)**2)                                             # chin
    v.co=(px,py,pz)
P=[]
for i in range(9): k=i/8; P.append(((0,-.196-.046*k**1.3,.062-.118*k),.0165+.0125*k,(1,1,1)))
P+=[((0,-.246,-.056),.031,(1.05,.95,.85))]+[((s*.027,-.224,-.063),.021,(1,1,.85)) for s in (-1,1)]
for s in (-1,1): P+=[((s*.200,.022,-.005),.056,(.34,.62,1.1)),((s*.196,.012,-.045),.026,(.6,.7,1))]
t=solid('p',P); me=bpy.data.meshes.new('t'); t.to_mesh(me); bm.from_mesh(me); t.free()
skull=fuse('skull',bm,.0050,7)
tree=BVHTree.FromPolygons([v.co[:] for v in skull.vertices],[p.vertices[:] for p in skull.polygons])
def fy(x,z):
    h=tree.ray_cast(Vector((x,-1,z)),Vector((0,1,0))); return h[0].y if h[0] else -.15
def sdseg(a,b,c,d,x): return 0
def beard_sd(p):       # >0 inside the beard
    x,y,z=abs(p.x),p.y,p.z
    top=(-.118 if x<.055 else -.118+.105*ss(.055,.175,x)**1.15)      # cheek line, rising to the sideburn
    a=top-z
    if x>.150 and y>-.13: a=max(a,min(.055-z,(x-.168)))               # sideburn strip
    a=min(a,-.030+.0-y+.085*ss(-.05,-.2,z)) if y>-.05 else a          # stops at the ear / under the jaw
    m=((x/.060)**2+((z+.138)/.030)**2)**.5-1; a=min(a,m*.030)         # open round the mouth, clean gap below the lip
    return a
def shell(n,mat_,f,par):
    me=skull.copy(); me.materials.clear(); me.materials.append(M[mat_])
    CN=[(v.co.copy(),v.normal.copy()) for v in skull.vertices]
    for v,(c,nr) in zip(me.vertices,CN): v.co=c+nr*f(c,nr)
    for p in me.polygons: p.use_smooth=True
    o=_link(bpy.data.objects.new(n,me),par); O[n]=o; return o
def bf(p,n):
    k=beard_sd(p); g=.0035*sin(p.x*190+8*noise.noise(p*14))*ss(0,.03,k); return -.012+.025*ss(-.006,.016,k)+g+.010*ss(-.19,-.27,p.z)*ss(0,.02,k)
def hair_sd(p):
    x,y,z=abs(p.x),p.y,p.z
    if y<-.03: line=.135+.030*ss(.05,.13,x)-.11*ss(.155,.185,x)
    elif y<.06: line=.070
    else: line=.070-.085*ss(.06,.16,y)
    return z-line
sk=shell('skin','skin',lambda p,n:0,HC); at=sk.data.color_attributes.new('Col','FLOAT_COLOR','POINT'); A=[Vector(lin(c)) for c in (SPEC['skin'],SPEC['fade'],SPEC['blush'])]
for i,v in enumerate(sk.data.vertices):
    p=v.co; c=A[0]; x=abs(p.x); k=0
    if p.y>-.12 and p.z>-.10 and not (x>.19 and -.06<p.y<.07 and p.z<.05): k=ss(-.07 if p.y>.05 else -.01,.075,p.z)*ss(-.13,-.06,p.y)*(SPEC['hair']!='bald')
    c=c.lerp(A[1],.92*k); b_=math.exp(-((x-.105)/.04)**2-((p.z+.055)/.03)**2) if p.y<0 else 0; c=c.lerp(A[2],.38*b_+(.30 if p.y<-.235 and p.z<-.03 else 0)); at.data[i].color=c
bd=shell('beard','beard',bf if SPEC['beard'] else (lambda p,n:-.03),HC)
if SPEC['hair']!='bald': shell('cap','hair',lambda p,n:-.006+(.006+.026*ss(-.002,.034+.085*ss(-.11,-.02,p.y),hair_sd(p)))*ss(-.008,.012,hair_sd(p))+.026*ss(.13,.25,p.z)+.0016*sin(p.x*160+p.z*60)*ss(.02,.08,hair_sd(p)),HC)
for o in (sk,bd):                                                      # jaw: the chin and beard drop when he speaks
    o.shape_key_add(name='Basis'); kb=o.shape_key_add(name='jaw')
    for i,v in enumerate(o.data.vertices):
        p=v.co; w=ss(-.128,-.165,p.z)*ss(.10,-.08,p.y); kb.data[i].co=p+Vector((0,.010*w,-.046*w))
# ---- quiff: sculpted locks sweeping up, back and to his left
def sweep(pts,rad,flat=.72,n=26):
    out=[]                                                     # a lock: overlapping balls along a smooth curve
    for i in range(n):
        t=i/(n-1)*(len(pts)-1); k=min(len(pts)-2,int(t)); u=t-k; p=[Vector(pts[max(0,min(len(pts)-1,k+d))]) for d in (-1,0,1,2)]
        c=.5*((2*p[1])+(p[2]-p[0])*u+(2*p[0]-5*p[1]+4*p[2]-p[3])*u*u+(3*p[1]-p[0]-3*p[2]+p[3])*u**3); q=i/(n-1); out.append((c,rad*(.55+.45*ss(0,.25,q))*(1-.72*ss(.55,1,q)),(flat,1,1)))
    return out
LK=[]
if SPEC['hair']=='quiff':
    for row,(y0,n,h,ln,rr) in enumerate(((-.135,8,.118,.25,.030),(-.075,8,.105,.24,.031),(-.01,7,.080,.20,.031),(.06,6,.045,.15,.030))):
        for i in range(n):
            u=i/(n-1)*2-1; x0=u*(.128-.010*row); z0=.150+.050*(1-u*u)+.026*min(row,1.5); hh=h*(1-.45*u*u)*(1+.38*(u+.05)); q=random.uniform(-.006,.006)
            LK+=sweep([(x0*.74,y0+.055,z0-.012),(x0*.95-.004,y0-.028+.012*row,z0+hh*.45+q),(x0+.030,y0+.005,z0+hh+q),(x0+.058-.03*max(0,u),y0+ln*.55,z0+hh*.80),(x0+.040-.05*max(0,u),y0+ln,z0+hh*.10)],rr)
elif SPEC['hair']=='bun':                                     # swept back into a bun
    for i in range(11):
        u=i/10*2-1; LK+=sweep([(u*.13,-.13+.03*u*u,.125+.02*(1-u*u)),(u*.15,-.05,.215+.02*(1-u*u)),(u*.13,.10,.20),(u*.04,.20,.13)],.034)
    LK+=[((0,.235,.17),.078,(1,1,1)),((0,.20,.13),.05,(1.1,1,1))]+[((.03*cos(a),.245+.03*sin(a),.195),.045,(1,1,1)) for a in (0,2,4)]
elif SPEC['hair']=='bob':                                     # chin-length with a fringe
    for i in range(15):
        a=-2.0+4.0*i/14; x,y=sin(a)*.205,cos(a)*.205+.01; LK+=sweep([(0,.02,.265),(x*.75,y*.75,.235),(x*1.05,y*1.05,.08),(x*1.10,y*1.08,-.12),(x*.98,y*1.0,-.17)],.044,1)
    for i in range(7): u=i/6*2-1; LK+=sweep([(u*.05,-.02,.255),(u*.12,-.15,.205),(u*.145,-.205+.03*u*u,.125)],.036,1)
elif SPEC['hair']=='curly':
    for i in range(70):
        z=1-i/69*.95; r_=sqrt(max(0,1-z*z)); a=i*2.4; p=Vector((r_*cos(a)*.205,r_*sin(a)*.215+.015,z*.285+.01))
        if hair_sd(p)>-.01: LK.append((p,random.uniform(.040,.056),(1,1,1)))
elif SPEC['hair']=='short':
    for i in range(9): u=i/8*2-1; LK+=sweep([(u*.13,-.14+.03*u*u,.13+.03*(1-u*u)),(u*.12+.02,-.06,.235-.03*u*u),(u*.10+.02,.08,.235-.03*u*u),(u*.07,.17,.16)],.032)
if LK:
    me=fuse('hair',solid('h',LK),.0052,5); me.materials.append(M['hair']); [setattr(p,'use_smooth',True) for p in me.polygons]; _link(bpy.data.objects.new('hairm',me),HC)
# ---- eyes, lids, brows
ER=.049
for s in (-1,1):
    n='L' if s<0 else 'R'; e=_emp('eye'+n,(s*.080,fy(s*.080,.030)+.024,.030),HC); e.scale=(1.06,1,1); ball('ew'+n,ER,(0,0,0),'white',e); g=_emp('look'+n,(0,0,0),e)
    ball('ir'+n,.0255,(0,-.0405,0),'iris',g,(1,.40,1)); ball('pu'+n,.0150,(0,-.0470,0),'black',g,(1,.34,1)); ball('gl'+n,.0060,(-.010,-.0515,.011),'glint',g,(1,.5,1))
    for nm,sg in (('up',1),('lo',-1)):
        bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=48,v_segments=32,radius=ER+.003); bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z*sg<-.001],context='VERTS')
        h=_emp(nm+n,(0,0,0),e); o=mesh(nm+'m'+n,bm,'lid',par=h); q=o.modifiers.new('s','SOLIDIFY'); q.thickness=.007; q.offset=1
        if sg>0: tube('lash'+n,[((ER+.006)*cos(a),-(ER+.007)*sin(a),.001) for a in [pi*k/8 for k in range(9)]],.0042,'hair',h)
    tube('brow'+n,[(0,0,0)]*4,.0165*SPEC.get('brow',1),'hair',HC,[.75,1.08,.95,.25])
# ---- mouth and moustache
MZ=-.137; MY=fy(0,MZ)
ball('cav',.05,(0,MY+.006,MZ),'mouth',HC,(1,.30,1)); ball('ton',.030,(0,MY,MZ),'tongue',HC,(1,.35,.6)); box('teeth',(.056,.012,.014),(0,MY,MZ),'teeth',HC,.004)
tube('lipU',[(0,0,0)]*7,.0062,'lip',HC,[.3,.8,1,1,1,.8,.3]); tube('lipD',[(0,0,0)]*7,.0085,'lip',HC,[.3,.8,1,1.1,1,.8,.3])
for s in (-1,1): tube('mus'+('L' if s<0 else 'R'),[(0,0,0)]*5,(.0155 if SPEC['beard'] or SPEC.get('mous') else .0004),'beard',HC,[.62,1.05,1.0,.80,.45])
# ---- torso: shirt lofted from waist to shoulders, pivoting at the belt
prof=[(-.035,.163,.118),(.00,.172,.126),(.05,.178,.128),(.14,.186,.128),(.26,.214,.140),(.37,.240,.150),(.45,.262,.146),(.51,.262,.134),(.55,.215,.112),(.585,.130,.090),(.61,.088,.078)]
def ring(z):
    for a,b in zip(prof,prof[1:]):
        if z<=b[0]: k=(z-a[0])/(b[0]-a[0]); k=k; return a[1]+(b[1]-a[1])*k,a[2]+(b[2]-a[2])*k
    return prof[-1][1:]
NZ,NA=90,120
def torso(n,mat_,f,par):
    bm=bmesh.new(); R_=[]
    for j in range(NZ+1):
        z=-.035+.645*j/NZ; w,d=ring(z); rr=[]
        for i in range(NA):
            a=2*pi*i/NA; c,s_=cos(a),sin(a); e=.84; x=w*math.copysign(abs(c)**e,c); y=d*math.copysign(abs(s_)**e,s_)+.012
            if s_<0: y-=.016*math.exp(-((z-.37)/.08)**2)*(1-math.exp(-((x)/.05)**2))             # chest
            o=Vector((x,y-.012,0)).normalized(); q=f(x,y,z,o); rr.append(bm.verts.new((x+o.x*q,y+o.y*q,z)))
        R_.append(rr)
    for j in range(NZ):
        for i in range(NA): bm.faces.new((R_[j][i],R_[j][(i+1)%NA],R_[j+1][(i+1)%NA],R_[j+1][i]))
    return mesh(n,bm,mat_,(0,0,0),par)
def folds(x,y,z,o):
    v=Vector((x*3.2,y*3,z*9)); q=.008*noise.noise(v)*(1+1.3*ss(.16,-.02,z)); q+=.006*sin(z*58+x*16+4*noise.noise(v*.6))*ss(.15,0,z)
    q+=.006*sin((z-abs(x)*1.1)*70)*math.exp(-((abs(x)-.19)/.045)**2-((z-.40)/.07)**2); return q+.012*math.exp(-((z-.015)/.022)**2)
def Vneck(x,z): return (z-.425)*.50-abs(x)
torso('shirt','shirt',folds,chest)
torso('vn','skin2',lambda x,y,z,o:-.02+.026*ss(-.004,.004,Vneck(x,z) if y<0 else -1),chest)
torso('plk','shirt2',lambda x,y,z,o:-.02+(.024 if abs(abs(x)-.014)<.0022 and y<0 and z<.42 else 0)+folds(x,y,z,o),chest)
fr=lambda x,z:-(ring(z)[1]*(max(0,1-(abs(x)/ring(z)[0])**(2/.84)))**(.42))+.012-.016*math.exp(-((z-.37)/.08)**2)*(1-math.exp(-(x/.05)**2))
for z in (.08,.17,.26,.35,.43): cyl('bt',.0075,.006,(0,fr(0,z)-.010,z),'shirt2',chest,rot=(pi/2,0,0),bevel=.001,seg=16)
for s in (-1,1):
    c=prism('col',[(0,0),(.085,.012),(.098,-.045),(.030,-.095)],.014,'shirt',(s*.014,-.112,.562),chest,(-.50,0,s*-.20),.005,(s,1,1))
    for p in c.data.polygons: pass
torus('colb',.090,.021,(0,.006,.585),'shirt',chest,(.20,0,0),(1,.92,1.1))
if SPEC.get('ved'):
    pk=_emp('pk',(-.112,fr(-.112,.335)-.010,.335),chest); pk.rotation_euler=(.05,0,-.22); box('pkt',(.090,.010,.085),(0,0,-.03),'shirt',pk,.006); box('pke',(.094,.013,.014),(0,-.001,.010),'shirt2',pk,.004)
    cyl('pen',.0085,.085,(.006,.002,.035),'gold',pk,bevel=.002,seg=16); cyl('pen2',.0092,.018,(.006,.002,.082),'belt',pk,bevel=.003,seg=16)
    pn=_emp('pin',(-.118,fr(-.118,.455)-.012,.455),chest); pn.rotation_euler=(-.20,0,-.25); cyl('pn1',.023,.008,(0,0,0),'gold',pn,rot=(pi/2,0,0),bevel=.002); cyl('pn2',.019,.010,(0,-.001,0),'belt',pn,rot=(pi/2,0,0),bevel=.002); prism('pn3',[((.016 if i%2==0 else .005)*sin(pi*i/4),(.016 if i%2==0 else .005)*cos(pi*i/4)) for i in range(8)],.014,'gold',(0,-.003,0),pn,bevel=.001)
# ---- hips, belt
ball('pel',.17,(0,.012,-.055),'trou',hips,(1,.78,.62)); torus('beltm',.166,.019,(0,.012,-.018),'belt',hips,scale=(1.03,.75,1.25)); box('bkl',(.050,.014,.040),(0,-.134,-.018),'steel',hips,.005); box('bk2',(.032,.016,.022),(0,-.136,-.018),'belt',hips,.003)
tube('neck',[(0,0,0)]*3,.082,'skin2',radii=[1.12,1,.98])
FI={}
for s in (-1,1):
    n='L' if s<0 else 'R'
    tube('slv'+n,[(0,0,0)]*5,.080,'shirt',radii=[1.10,1.02,.90,.92,.95]); tube('fa'+n,[(0,0,0)]*3,.052,'skin2',radii=[1.05,1.0,.78]); c=_emp('cuf'+n,(0,0,0),None); c.rotation_mode='QUATERNION'; torus('cf1'+n,.066,.017,(0,0,0),'shirt',c,scale=(1,1,1.25)); torus('cf2'+n,.068,.006,(0,0,.018),'shirt2',c)
    ball('shd'+n,.090,(s*.226,.010,.470),'shirt',chest,(1,.92,.98))
    h=_emp('hand'+n,(0,0,0),None); h.rotation_mode='QUATERNION'; h.scale=(1.28,)*3
    bm=solid('pm',[((0,0,-.040),.040,(1.0,.52,1.05)),((0,0,-.010),.030,(1,.62,1)),((s*-.0,0,-.062),.036,(1.05,.48,.7))]); me=fuse('palm',bm,.0045,4); me.materials.append(M['skin2']); [setattr(p,'use_smooth',True) for p in me.polygons]; _link(bpy.data.objects.new('palm'+n,me),h)
    for i in range(4):
        k=(i-1.5); a=_emp(f'f{n}{i}a',(k*.0185,0,-.076+.004*abs(k)),h); ln=(.033,.037,.035,.028)[i if s<0 else i]
        tube(f'fm{n}{i}a',[(0,0,.008),(0,0,-ln*.5),(0,0,-ln)],.0108,'skin2',a); b=_emp(f'f{n}{i}b',(0,0,-ln),a); tube(f'fm{n}{i}b',[(0,0,0),(0,0,-ln*.45),(0,0,-ln*.82)],.0104,'skin2',b,[1,1,.85])
    ta=_emp('t'+n+'a',(-s*.030,.006,-.022),h); tube('tm'+n+'a',[(0,0,.006),(0,0,-.018),(0,0,-.036)],.0130,'skin2',ta); tb=_emp('t'+n+'b',(0,0,-.036),ta); tube('tm'+n+'b',[(0,0,0),(0,0,-.014),(0,0,-.027)],.0122,'skin2',tb,[1,1,.85])
    if s>0 and SPEC.get('ved'): w=_emp('watch',(0,0,.030),h); torus('wst',.032,.0075,(0,0,0),'strap',w,scale=(1.05,.95,1.7)); cyl('wdl',.0175,.012,(0,-.034,0),'gold',w,rot=(pi/2,0,0),bevel=.003); cyl('wdf',.0135,.014,(0,-.0345,0),'cream',w,rot=(pi/2,0,0),bevel=.001)
    tube('leg'+n,[(0,0,0)]*5,.088,'trou',radii=[.98,1.05,.92,.82,.80])
    f=_emp('foot'+n,(0,0,0),None); f.rotation_mode='QUATERNION'
    bm=solid('sh',[((0,.015,.050),.058,(.95,1.1,.85)),((0,-.055,.040),.056,(.95,1.25,.66)),((0,-.105,.034),.050,(1.0,1.15,.60))]); me=fuse('shoe',bm,.006,6); me.materials.append(M['shoe']); [setattr(p,'use_smooth',True) for p in me.polygons]; _link(bpy.data.objects.new('shoe'+n,me),f)
    o=ball('sol'+n,.066,(0,-.045,.012),'sole',f,(.90,1.90,.24)); box('heel'+n,(.095,.075,.030),(0,.040,.012),'sole',f,.012)
# ---- extras: hats, glasses, apron, scarf
X=SPEC.get('extra',())
if 'glasses' in X:
    for s in (-1,1): torus('gls',.054,.006,(s*.080,fy(s*.080,.03)-.030,.030),'belt',HC,rot=(pi/2,0,0))
    tube('glb',[(-.028,fy(0,.03)-.012,.040),(0,fy(0,.04)-.016,.050),(.028,fy(0,.03)-.012,.040)],.005,'belt',HC)
    for s in (-1,1): tube('glt',[(s*.132,fy(.1,.03)-.01,.038),(s*.205,-.05,.045),(s*.210,.03,.03)],.005,'belt',HC)
if 'cap' in X: c=_emp('hatE',(0,0,0),HC); ball('hcp',.232,(0,.01,.085),'hatc',c,(1,1.05,.86)); cyl('hbr',.15,.018,(0,-.235,.115),'hatc',c,rot=(.12,0,0),bevel=.006)
if 'beanie' in X: c=_emp('hatE',(0,0,0),HC); ball('hcp',.222,(0,.030,.150),'hatc',c,(1,1.04,.92)); torus('hbn',.212,.030,(0,.022,.172),'hat2',c,(-.10,0,0),(1,1.04,1.3)); ball('hpm',.060,(0,.03,.385),'hat2',c)
if 'straw' in X: c=_emp('hatE',(0,0,0),HC); cyl('hbr',.40,.016,(0,.01,.135),'hatc',c,bevel=.006); ball('hcp',.215,(0,.01,.130),'hatc',c,(1,1.05,.85)); torus('hbn',.212,.016,(0,.01,.155),'hat2',c)
if 'scarf' in X: torus('sc1',.125,.046,(0,.0,.585),'scarf',chest,(.12,0,0),(1.05,1,.95)); tube('sc2',[(.06,-.12,.57),(.09,-.19,.45),(.08,-.185,.27)],.046,'scarf',chest,[.8,1,1.15])
if 'apron' in X: torso('apr','apron',lambda x,y,z,o:-.02+.034*(1 if (y<0 and abs(x)<.150 and z<.40) else 0),chest); tube('aps',[(-.10,-.13,.40),(-.10,-.08,.58),(0,.06,.62),(.10,-.08,.58),(.10,-.13,.40)],.010,'apron',chest)
