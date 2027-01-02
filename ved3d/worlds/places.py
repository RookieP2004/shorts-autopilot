"""Reusable places. Each function builds one world; build_worlds.py saves them all to assets/worlds.blend, films only load them."""
def vgrid(n,x0,x1,y0,y1,nx,ny,h,c,m,loc=(0,0,0),wp=None):
    vs=[];cs=[]
    for j in range(ny+1):
        for i in range(nx+1):
            x=x0+(x1-x0)*i/nx; y=y0+(y1-y0)*j/ny; x,y=(wp(x),wp(y)) if wp else (x,y); z=h(x,y); vs.append((x,y,z)); cs.append(c(x,y,z))
    fs=[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)]
    me=bpy.data.meshes.new(n); me.from_pydata(vs,[],fs); me.update(); a=me.color_attributes.new('Col','FLOAT_COLOR','POINT'); a.data.foreach_set('color',[q for v in cs for q in v])
    for p in me.polygons: p.use_smooth=True
    me.materials.append(M[m]); o=_link(bpy.data.objects.new(n,me)); o.location=loc; O[n]=o; return o
NZ=lambda *v: noise.noise(Vector((tuple(v)+(0,))[:3])); mixc=lambda a,b,t:tuple(a[i]+(b[i]-a[i])*max(0,min(1,t)) for i in range(4))
ridge=lambda x,y,s=0: 1-abs(NZ(x,y,s))*2
def newmats():
    for n,h,ro,at,em in (('land','#FFFFFF',.85,'Col',0),('skyd','#9FD6F0',1,'Col',1),('snow','#F4F8FC',.6,None,0),('rock','#6E6A70',.9,None,0),('cloudw','#FFFFFF',1,None,0),('sunb','#FFD54A',1,None,6),('sunh','#FFB020',1,None,2.2),('stripeA','#F26B3A',.8,None,0),('stripeB','#FFF3DC',.8,None,0),('towel','#2FA7A0',.9,None,0),('brick','#C8694A',.85,None,0),('plasterA','#F2C879',.85,None,0),('plasterB','#7FB7B2',.85,None,0),('plasterC','#E79A8B',.85,None,0),('plasterD','#9DB0D8',.85,None,0),
      ('road','#5A5C66',.9,None,0),('walkway','#D9CDB8',.9,None,0),('window','#BFE4F0',.2,None,0),('windowL','#FFE2A0',.4,None,1.2),('leaf','#5FA04E',.9,None,0),('trunk','#7A5236',.9,None,0),('steelb','#8C97A6',.3,None,0),('panel','#B98A55',.45,None,0),('photon','#FFC21A',1,None,4),('hot','#FF5A2A',1,None,1.8),('cold','#5AB8FF',1,None,1.4),('ocean','#2E79B8',.4,None,0),('starw','#FFFFFF',1,None,5),('flake','#F4F8FC',1,None,1.1),('ink','#26242C',.8,None,0),('merc','#E33B34',.3,None,.5),('icec','#8CCBF2',.12,None,0),('bubble','#BFE6FF',.05,None,0)):
        M[n]=mat(n,h,ro,.1,8,.06,0,em,0,at,0)
def dome(n,top,hor,low,R=260,z0=-.15):
    bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=64,v_segments=48,radius=R); bmesh.ops.reverse_faces(bm,faces=bm.faces); o=mesh(n,bm,'skyd'); me=o.data; a=me.color_attributes.new('Col','FLOAT_COLOR','POINT'); T,H_,L_=lin(top),lin(hor),lin(low)
    for v in me.vertices: z=v.co.z/R; a.data[v.index].color=mixc(H_,T,(z/.55)**.7) if z>0 else mixc(H_,L_,-z/.3)
    o['sky']=1; o['noink']=1; o['nogeo']=1; o.visible_shadow=False; o.visible_diffuse=False; o.visible_glossy=False; return o
def cloudpuff(n,loc,s,seed):
    random.seed(seed); bm=bmesh.new()
    for i in range(9):
        a=random.uniform(0,6.28); r_=random.uniform(.2,1); m=Matrix.Translation((cos(a)*r_*1.5,sin(a)*r_*.6,random.uniform(-.1,.45)))@Matrix.Scale(random.uniform(.45,.95),4); bmesh.ops.create_uvsphere(bm,u_segments=18,v_segments=12,radius=1,matrix=m)
    return mesh(n,bm,'cloudw',loc,None,(s,s,s*.75))
def summit():
    SN,RK,IC=lin('#F3F8FD'),lin('#6B6570'),lin('#A9CBE6')
    def h(x,y):
        r_=sqrt(x*x+(y*.95)**2); k=max(0,r_-1.55); return -k*(.62+.30*NZ(math.atan2(y,x)*1.3,0,3))-.5*min(1,k*.7)*abs(NZ(x*.8,y*.8,1))*1.6-.22*min(1,k)*ridge(x*1.9,y*1.9)+.035*NZ(x*1.7,y*1.7,5)
    def c(x,y,z):
        e=.15; s_=sqrt((h(x+e,y)-h(x-e,y))**2+(h(x,y+e)-h(x,y-e))**2)/(2*e); return mixc(mixc(SN,IC,.25+.5*NZ(x*.6,y*.6,9)),RK,(s_-1.25)*1.5+.35*NZ(x*.9,y*.9,2)-.25*max(0,sqrt(x*x+y*y)-6)*.12)
    vgrid('peak',-1,1,-1,1,250,250,h,c,'land',wp=lambda u:3.2*u+25*u*abs(u)**2)
    def h2(x,y): q=ridge(x*.045,y*.045,2)*.62+ridge(x*.11,y*.11,4)*.26+ridge(x*.27,y*.27,6)*.10; return -24+22*max(0,q)**1.7*min(1,(y-6)/14)
    vgrid('range',-95,95,12,120,210,120,h2,lambda x,y,z:mixc(lin('#5C6488'),SN,(z+15.5)/2.6+.8*NZ(x*.3,y*.3,3)),'land')
    vgrid('sea',-140,140,-30,160,120,90,lambda x,y:-15+1.3*NZ(x*.12,y*.12)+.7*NZ(x*.33,y*.33,3),lambda *a:lin('#FDFBFF'),'land')
    dome('sky','#2F86D6','#CFEBF7','#F6F3EE')
    o=ball('sun',9,(20,165,62),'sunb',seg=48); o['noink']=1; o['nogeo']=1; o=ball('sunhalo',13,(20.3,166,62.2),'sunh',scale=(1,.02,1),seg=48); o['noink']=1; o['nogeo']=1
    for i,(x,y,z,s_) in enumerate(((-26,60,4,3.6),(30,52,-2,3),(-12,84,13,4.2),(46,92,16,5),(-52,96,18,6))): cloudpuff(f'cl{i}',(x,y,z),s_,i+3)
    e=_emp('flag',(1.05,.95,0),None); cyl('pole',.022,2.5,(0,0,1.25),'wood',e,bevel=.004)
    f=prism('pennant',[(0,.17),(.74,0),(0,-.17)],.02,'red',(.02,0,2.25),e,bevel=.005); f['sway']=1
    c0=_emp('chair',(0,0,0),None)                                                          # beach chair, seat at .42
    for s_ in(-1,1): tube(f'ca{s_}',[(s_*.36,-.55,.02),(s_*.36,-.1,.42),(s_*.36,.45,.98)],.028,'wood',c0); tube(f'cb{s_}',[(s_*.36,.55,.02),(s_*.36,.05,.44),(s_*.36,-.48,.46)],.028,'wood',c0)
    for i in range(7): x=(i-3)*.097; tube(f'cs{i}',[(x,.43,.97),(x,.20,.52),(x,-.05,.40),(x,-.46,.45)],.046,'stripeA' if i%2 else 'stripeB',c0)
    u=_emp('umb',(-1.05,.55,0),None); u.rotation_euler=(.10,-.16,.2); cyl('ustem',.026,2.6,(0,0,1.3),'wood2',u,bevel=.004)
    for i in range(10):
        bm=bmesh.new(); a0,a1=2*pi*i/10,2*pi*(i+1)/10; rows=[]
        for j in range(7):
            t=j/6; r_=1.15*t; z_=2.62-.50*t**1.9; rows.append([bm.verts.new((cos(a0+(a1-a0)*q/4)*r_*(1-.03*sin(pi*q/4)),sin(a0+(a1-a0)*q/4)*r_*(1-.03*sin(pi*q/4)),z_)) for q in range(5)] )
        for j in range(6):
            for q in range(4): bm.faces.new((rows[j][q],rows[j][q+1],rows[j+1][q+1],rows[j+1][q]))
        bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.0001); o=mesh(f'up{i}',bm,'stripeB' if i%2 else 'stripeA',(0,0,0),u); sm=o.modifiers.new('so','SOLIDIFY'); sm.thickness=.02
    prism('towelp',[(-.42,-.8),(.42,-.8),(.42,.8),(-.42,.8)],.02,'towel',(-.05,-.10,.02),None,(pi/2,0,.1),.008)
    b=_emp('ball',(.95,-.55,.19),None); 
    for i in range(6): 
        bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=36,v_segments=18,radius=.19); bmesh.ops.delete(bm,geom=[q for q in bm.faces if int(((math.atan2(q.calc_center_median().y,q.calc_center_median().x)+pi)/(2*pi))*6)!=i],context='FACES'); mesh(f'bb{i}',bm,('red','stripeB','teal','stripeB','blue','stripeB')[i],(0,0,0),b)
    for i in range(7): bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=True,segments=14,radius1=.016-.0012*abs(i-3),radius2=.001,depth=.13-.022*abs(i-3)); mesh(f'icicle{i}',bm,'icec',(0,0,-5),None,rot=(pi,0,0))
def space():
    dome('sky','#0A0F2C','#131A45','#070A1E',R=400); random.seed(3); pr=ball('st',.5,(0,0,-900),'starw',seg=8); me=pr.data
    for i in range(260):
        v=Vector((random.gauss(0,1),abs(random.gauss(0,1))+.3,random.gauss(0,1))).normalized()*random.uniform(200,330); o=_link(bpy.data.objects.new(f'st{i}',me)); o.location=v; o.scale=(random.uniform(.5,1.9),)*3; O[f'st{i}']=o; o['noink']=1; o['nogeo']=1
    o=ball('sun',3.4,(0,0,0),'sunb',seg=64); o['noink']=1; o=ball('sunhalo',4.3,(0,.4,0),'sunh',scale=(1,.02,1),seg=48); o['noink']=1
    for i in range(14): a=2*pi*i/14; tube(f'ray{i}',[(cos(a)*4.9,1.2,sin(a)*4.9),(cos(a)*(6.0+.5*(i%2)),1.2,sin(a)*(6.0+.5*(i%2)))],.16,'sunh')
    OC,G1,G2,SN=lin('#2B7FC4'),lin('#62B35A'),lin('#D9B872'),lin('#F4F8FC'); e=_emp('earth',(0,0,0),None); bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=7,radius=1); cs=[]
    for v in bm.verts:
        p=v.co.copy(); n_=NZ(*(p*1.5+Vector((3.1,0,1))))+.5*NZ(*(p*3.4))+.22*NZ(*(p*8)); l=max(0,min(1,(n_-.02)*26)); c_=mixc(OC,mixc(G1,G2,(n_-.25)*5),l); c_=mixc(c_,SN,(abs(p.z)-.84+.05*n_)*30); cs.append(c_); v.co*=1+.018*l+.03*max(0,n_-.25)*l
    o=mesh('globe',bm,'land',(0,0,0),e); a=o.data.color_attributes.new('Col','FLOAT_COLOR','POINT'); a.data.foreach_set('color',[q for c_ in cs for q in c_])
    random.seed(9)
    for i in range(9): v=Vector((random.gauss(0,1),-abs(random.gauss(0,1)),random.gauss(0,.7))).normalized(); q=cloudpuff(f'ec{i}',v*1.07,.065,i+20); q.parent=e; q.rotation_euler=v.to_track_quat('Z','Y').to_euler(); q.scale=(.075,.075,.03)
    bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=True,segments=30,radius1=.085,radius2=.004,depth=.13); bmesh.ops.subdivide_edges(bm,edges=bm.edges,cuts=6,use_grid_fill=True)
    for v in bm.verts: q=NZ(*(v.co*40)); v.co.x*=1+.35*q; v.co.y*=1+.35*q
    SNc,RK=lin('#F4F8FC'),lin('#7A6A62'); cs=[mixc(RK,SNc,(v.co.z-.005+.02*NZ(*(v.co*60)))*60) for v in bm.verts]; o=mesh('mount',bm,'land',(0,0,1.06),e); a=o.data.color_attributes.new('Col','FLOAT_COLOR','POINT'); a.data.foreach_set('color',[q for c_ in cs for q in c_])
    for i in range(46): o=ball(f'dot{i}',.07,(0,0,-900),'stripeB',seg=10)
def building(n,x,y,w,d,h,m,side,floors,aw):
    e=_emp(n,(x,y,0),None); box(n+'b',(w,d,h),(0,0,h/2),m,e,.05); box(n+'r',(w+.16,d+.16,.16),(0,0,h+.05),'stripeB',e,.04); s_=-side
    cols=max(2,int(d/1.15))
    for f in range(1,floors):
        for i in range(cols):
            yy=-d/2+d*(i+.5)/cols; zz=.6+f*(h-.4)/floors; box(f'{n}w{f}{i}',(.08,.52,.74),(s_*w/2,yy,zz+.35),'windowL' if (f*3+i*5)%7==0 else 'window',e,.02); box(f'{n}s{f}{i}',(.16,.64,.07),(s_*(w/2+.05),yy,zz-.06),'stripeB',e,.015)
    box(n+'shop',(.08,d*.72,1.5),(s_*w/2,0,1.0),'window',e,.03); box(n+'door',(.1,.6,1.7),(s_*(w/2+.01),d*.38,.85),'wood2',e,.03)
    if aw:
        for i in range(8): dd=d*.74/8; o=box(f'{n}a{i}',(.85,dd,.05),(s_*(w/2+.38),-d*.37+dd*(i+.5),2.02),aw if i%2 else 'stripeB',e,.012,(0,s_*.42,0))
def street():
    dome('sky','#4BA3E3','#DDF1F6','#DDF1F6')
    vgrid('road',-2.3,2.3,-9,60,24,160,lambda x,y:.012*NZ(x,y*.5),lambda x,y,z:mixc(lin('#62646F'),lin('#747682'),NZ(x*2,y*2)+.4),'land',(0,0,0))
    for s_ in(-1,1): box(f'kerb{s_}',(3.2,70,.16),(s_*3.85,25,.02),'walkway',None,.04)
    for i in range(13): box(f'dash{i}',(.14,1.1,.02),(0,-5+i*3,.02),'stripeB',None,.005)
    ms=['plasterA','brick','plasterB','plasterC','plasterD','plasterA','brick','plasterB']; aws=['red','teal',None,'stripeA','blue',None,'red','teal']; random.seed(5)
    for s_ in(-1,1):
        y=-5
        for i in range(8): d=random.uniform(3.6,5.0); h=random.uniform(4.2,8.2); building(f'B{s_}{i}',s_*(5.3+1.0),y+d/2,2.2,d-.06,h,ms[(i*3+(s_>0)*4)%8],s_,int(h/1.55),aws[(i+(s_>0)*3)%8]); y+=d
    for i in range(6):
        s_=-1 if i%2 else 1; x,y=s_*2.75,1.8+i*3.7; cyl(f'tr{i}',.08,1.4,(x,y,.75),'trunk',r2=.06); bm=bmesh.new(); random.seed(i)
        for j in range(8): bmesh.ops.create_icosphere(bm,subdivisions=3,radius=random.uniform(.35,.55),matrix=Matrix.Translation((random.gauss(0,.28),random.gauss(0,.28),random.uniform(0,.75))))
        mesh(f'lf{i}',bm,'leaf',(x,y,1.55))
    for i in range(3): x,y=(-2.6 if i%2 else 2.6),4.2+i*6; tube(f'lp{i}',[(x,y,0),(x,y,2.5),(x,y,3.3),(x*.86,y,3.5),(x*.72,y,3.35)],.04,'ink'); ball(f'lb{i}',.14,(x*.72,y,3.25),'windowL',seg=20)
    def h3(x,y): return -2+24*max(0,1-sqrt(((x-3)/30)**2+((y-90)/22)**2))**.9*(.8+.35*ridge(x*.12,y*.12))
    vgrid('mtn',-50,60,62,110,120,60,h3,lambda x,y,z:mixc(lin('#6F8FA8'),lin('#F4F8FC'),(z-11)/2+NZ(x*.3,y*.3)),'land')
    e=_emp('stall',(-2.95,-.1,0),None); box('sttop',(.95,1.7,.08),(0,0,.82),'wood',e); [box(f'stl{i}',(.07,.07,.8),((-.4,.4)[i%2],(-.75,.75)[i//2],.42),'wood2',e) for i in range(4)]; random.seed(2)
    for i in range(40): ball(f'fr{i}',.075,(random.uniform(-.36,.36),random.uniform(-.72,.72),.92+.06*(i%3)),('red','stripeA','curtain','leaf')[(i//10)],e,seg=16)
    for i in range(7): box(f'sta{i}',(1.25,.25,.05),(0,-.75+i*.25,2.05),'teal' if i%2 else 'stripeB',e,.012,(0,.2,0))
    for s_ in(-1,1): cyl(f'stp{s_}',.03,2.0,(.45,s_*.8,1.0),'wood2',e,bevel=.005)
    merge('set',('ph','ht','sky'))
    for i in range(70): o=ball(f'ph{i}',.055,(0,0,-50),'photon',seg=12); o['noink']=1; o['nogeo']=1
    for i in range(46): o=ball(f'ht{i}',.085,(0,0,-50),'hot',seg=14); o['nogeo']=1
def elevator():
    dome('sky','#2A3550','#56648A','#1B2236')
    box('flo',(6.4,2.7,.1),(0,.35,-.05),'wood2',None,.01); box('cei',(6.4,2.7,.1),(0,.35,2.78),'panel',None,.01)
    for i in range(10): box(f'bk{i}',(.60,.08,2.7),((i-4.5)*.64,1.62,1.36),'panel' if i%2 else 'wood',None,.03)
    tube('rail',[(-3.2,1.5,.98),(0,1.5,.98),(3.2,1.5,.98)],.035,'gold')
    for s_,n in((-1,'L'),(1,'R')):
        e=_emp('wall'+n,(s_*.98,0,0),None); box('wa'+n,(.10,2.7,2.8),(s_*.05,.35,1.36),'panel',e,.02); box('fr'+n,(2.6,.16,3.4),(s_*1.32,-1.02,1.5),'steelb',e,.05)
        for j in range(3): box(f'wp{n}{j}',(.04,.66,2.1),(-s_*.012,-.42+j*.78,1.3),'wood',e,.02)
    box('lint',(12,.18,6.0),(0,-1.02,5.78),'steelb',None,.05); box('lobby',(12,9,.1),(0,-5.65,-.05),'walkway',None,.01); [box(f'pil{i}',(3.2,.14,9),(i*5.0,-1.06,4.4),'steelb',None,.05) for i in(-1,1)]; cyl('dial',.34,.06,(0,-1.14,3.02),'stripeB',None,rot=(pi/2,0,0)); e=_emp('needle',(0,-1.19,2.92),None); box('ndl',(.035,.03,.30),(0,0,.14),'red',e,.008)
    for i in range(7): a=-1.2+i*.4; ball(f'dd{i}',.022,(sin(a)*.27,-1.19,2.92+cos(a)*.27),'ink',seg=10)
    cyl('lamp',.42,.06,(0,.3,2.71),'bulb')
def section():
    """a mountain beside a giant thermometer, for anything that changes with height"""
    dome('sky','#3E8FDB','#E6F4F6','#BFE0C8')
    G,G2,RK,SN=lin('#6DB45A'),lin('#4F8E4C'),lin('#7C726F'),lin('#F4F8FC')
    def h(x,y):
        r_=sqrt(((x-3.4)/6.2)**2+((y-9)/6.4)**2); k=max(0,1-r_); return 15.5*k**1.25*(.84+.24*ridge(x*.35,y*.35,1))+.55*min(1,k*6)*ridge(x*.9,y*.9,2)-.10
    vgrid('mt',-16,18,-3.4,26,230,200,h,lambda x,y,z:mixc(mixc(mixc(G,G2,NZ(x,y)+.4),RK,(z-3.6+1.4*NZ(x*.7,y*.7,3))*.9),SN,(z-8.0+1.8*NZ(x*.8,y*.8,4))*1.1),'land')
    random.seed(8)
    for i in range(64):
        x,y=random.uniform(-9,11),random.uniform(1.8,7); z=h(x,y)
        if z>3.4 or -2.6<x<-.2: continue
        s_=random.uniform(.5,.95); bm=bmesh.new()
        for j in range(3): bmesh.ops.create_cone(bm,cap_ends=True,segments=14,radius1=.36-.08*j,radius2=.02,depth=.55,matrix=Matrix.Translation((0,0,.45+.30*j)))
        mesh(f'pine{i}',bm,'leaf',(x,y,z),None,(s_,)*3)
    for i,(x,y) in enumerate(((-4.1,3.4),(-5.5,4.6),(-3.2,5.2))): box(f'ho{i}',(.9,.7,.6),(x,y,h(x,y)+.28),('red','plasterA','plasterB')[i],None,.03); prism(f'hr{i}',[(-.58,0),(0,.48),(.58,0)],.85,'wood2',(x,y,h(x,y)+.58),bevel=.02)
    e=_emp('thermo',(-1.55,2.2,0),None); cyl('tg',.30,10.6,(0,0,5.9),'stripeB',e,bevel=.14); ball('tb0',.62,(0,0,.62),'stripeB',e); ball('tb',.47,(0,-.24,.62),'merc',e); cyl('tch',.13,10.0,(0,-.235,6.0),'ink',e,bevel=.06); c_=_emp('merch',(0,-.30,1.0),e); cyl('mer',.115,1,(0,0,.5),'merc',c_,bevel=.0)
    for i in range(11): box(f'tk{i}',(.40 if i%2==0 else .24,.05,.06),(.34 if i%2==0 else .28,-.22,1.4+i*.9),'ink',e,.01)
    b=ball('bub',1,(0,0,-60),'bubble',seg=64)
    for i in range(26): o=ball(f'mo{i}',.10,(0,0,-60),'hot',seg=18); o=ball(f'mc{i}',.10,(0,0,-60),'cold',seg=18)
    for i,(x,y,z,s_) in enumerate(((-9,18,9,1.5),(12,24,12,2),(-5,24,15,1.7),(3,1.5,9.6,.55))): cloudpuff(f'cl{i}',(x,y,z),s_,i+40)
def merge(n,skip):
    "weld everything that never moves into one object: many times faster per frame"
    bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); vs=[];fs=[];mi=[];cs=[];sm=[];ms=[]
    for k,o in list(O.items()):
        if k.startswith(skip) or o.type not in('MESH','CURVE') or o.get('sky'): continue
        e=o.evaluated_get(dg); me=e.to_mesh(); b=len(vs); mw=o.matrix_world; vs+=[tuple(mw@v.co) for v in me.vertices]; ca=me.color_attributes.get('Col'); cs+=[tuple(c.color) for c in ca.data] if ca else [(1,1,1,1)]*len(me.vertices); rm=[]
        for m in o.data.materials:
            if m not in ms: ms.append(m)
            rm.append(ms.index(m))
        for p in me.polygons: fs.append([b+i for i in p.vertices]); mi.append(rm[min(p.material_index,len(rm)-1)]); sm.append(p.use_smooth)
        e.to_mesh_clear(); O.pop(k); bpy.data.objects.remove(o,do_unlink=True)
    for k,o in list(O.items()):
        if o.type=='EMPTY' and not o.children: O.pop(k); bpy.data.objects.remove(o,do_unlink=True)
    me=bpy.data.meshes.new(n); me.from_pydata(vs,[],fs); [me.materials.append(m) for m in ms]; me.polygons.foreach_set('material_index',mi); me.polygons.foreach_set('use_smooth',sm); a=me.color_attributes.new('Col','FLOAT_COLOR','POINT'); a.data.foreach_set('color',[q for c in cs for q in c]); me.update(); me.set_sharp_from_angle(angle=.6); O[n]=_link(bpy.data.objects.new(n,me))
def kitchen():
    """Ved's kitchen (room, table, dishes), from worlds/kitchen.py; part of the special home style"""
    src=open(ROOT+'/worlds/kitchen.py',encoding='utf8').read().split('# ================= toast')[0]; exec(compile(src,'kitchen','exec'),globals())
    w=O['wall']; dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(w.evaluated_get(dg)); w.modifiers.clear(); w.data=me; bpy.data.objects.remove(O.pop('cut'),do_unlink=True)   # the window hole is baked in
    for i in range(4): O[f'lg{i}'].scale=(1,1,.81)                         # table height .86; shots may change it
    have={o.name for o in O.values()}
    for o in list(S.collection.objects):
        if o.name not in have: O['k_'+o.name]=o
PLACES={'kitchen':kitchen,'summit':summit,'space':space,'street':street,'elevator':elevator,'section':section}
def save_world(n,folder):
    """build one place and keep it as its own file, so the library only ever grows"""
    global O; keep=O; O={}; random.seed(1); newmats(); PLACES[n](); c_=bpy.data.collections.new('world_'+n); S.collection.children.link(c_); mm=set()
    for k,o in O.items():
        o.name=f'{n}.{k}'; c_.objects.link(o); S.collection.objects.unlink(o)
        if o.data is not None and hasattr(o.data,'materials'): mm|={m for m in o.data.materials if m}
    for m in mm: m.name=f'{n}|{m.name.split("|")[-1].split(".")[0]}'
    t=bpy.data.texts.new('world_'+n); t.write(json.dumps({k:o.name for k,o in O.items()})); p=os.path.join(folder,n+'.blend'); bpy.data.libraries.write(p,{c_,t},compress=True); print('PLACE',n,len(O),'pieces',os.path.getsize(p)//1024,'KB',flush=True); O=keep
def load_world(folder,n):
    """append one saved place; returns {key: object}"""
    with bpy.data.libraries.load(os.path.join(folder,n+'.blend')) as (src,dst): dst.collections=['world_'+n]; dst.texts=['world_'+n]
    man=json.loads(next(t for t in bpy.data.texts if t.name.startswith('world_'+n)).as_string()); c_=next(c for c in bpy.data.collections if c.name.startswith('world_'+n)); S.collection.children.link(c_); by={o.name:o for o in c_.objects}; return {k:by[v] for k,v in man.items() if v in by}
