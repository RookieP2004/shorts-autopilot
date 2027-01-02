# ================= the kitchen =================
WY=2.6
def extr(n,poly,t,m,par=None,loc=(0,0,0),bevel=.01,scale=(1,1,1),rot=(0,0,0)):        # outline in x,y; thickness in z
    bm=bmesh.new(); f=bm.faces.new([bm.verts.new((x,y,-t/2)) for x,y in poly]); r=bmesh.ops.extrude_face_region(bm,geom=[f]); bmesh.ops.translate(bm,vec=(0,0,t),verts=[v for v in r['geom'] if isinstance(v,bmesh.types.BMVert)])
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); return mesh(n,bm,m,loc,par,scale,rot,bevel)
def inst(o,par,loc=None): 
    q=_link(bpy.data.objects.new(o.name,o.data),par); q.location=o.location if loc is None else loc; q.scale=o.scale; q.rotation_euler=o.rotation_euler
    for m in o.modifiers:
        k=q.modifiers.new(m.name,m.type)
        for a in ('width','segments','limit_method','angle_limit'):
            if hasattr(m,a): setattr(k,a,getattr(m,a))
    return q
bm={0:bmesh.new(),1:bmesh.new()}
for i in range(-9,10):
    for j in range(-12,6):
        bmesh.ops.create_cube(bm[(i+j)%2],size=1,matrix=Matrix.Translation((i*.55,j*.55,-.05+random.uniform(-.003,.003)))@Matrix.Diagonal((.54,.54,.1,1)))
mesh('fa',bm[0],'tileA',bevel=.012); mesh('fb',bm[1],'tileB',bevel=.012)
w=box('wall',(12,.2,14),(0,WY+.1,7),'wall',bevel=0); cut=box('cut',(1.5,1,1.25),(-1.35,WY,2.05),'wall',bevel=0); cut.hide_render=True; cut.hide_viewport=True; b=w.modifiers.new('h','BOOLEAN'); b.object=cut; b.solver='EXACT'
for s in (-1,1): box('side',(.2,12,14),(s*4.6,-3,7),'wall',bevel=0)
box('dado',(9.4,.06,1.02),(0,WY-.03,.5),'wall2',bevel=.01); box('rail',(9.4,.10,.07),(0,WY-.05,1.04),'cab',bevel=.02)
for i in range(-10,11): box('pl',(.012,.02,.95),(i*.45,WY-.065,.5),'cab',bevel=.004)
me=None
for r_ in range(22):                                               # raised little wall dots, one shared mesh
    for c_ in range(-11,12):
        x=c_*.40+(.20 if r_%2 else 0); z=1.35+r_*.40
        if abs(x+1.35)<1.0 and 1.2<z<2.95: continue
        if me is None: me=ball('dot',.020,(0,0,-9),'wall2',None,(1,.3,1),seg=12).data
        o=_link(bpy.data.objects.new('dot',me)); o.location=(x,WY,z); o.scale=(1,.3,1)
# window
for a in ((1.62,.10,.10,0,.66),(1.62,.10,.10,0,-.66),(.10,.10,1.40,-.78,0),(.10,.10,1.40,.78,0),(1.5,.05,.05,0,.05),(.05,.05,1.25,0,0)): box('wf',a[:3],(-1.35+a[3],WY-.02,2.05+a[4]),'cab',bevel=.02)
box('sill',(1.8,.26,.07),(-1.35,WY-.10,1.36),'cab',bevel=.02)
bm=bmesh.new(); bmesh.ops.create_grid(bm,x_segments=1,y_segments=1,size=4); mesh('sky',bm,'sky',(-1.5,6,2.6),rot=(pi/2,0,0))
for i,(x,z,s) in enumerate(((-2.0,2.4,.34),(-1.7,2.45,.26),(-2.3,2.32,.24),(-.7,1.95,.26),(-.45,1.98,.2))): ball('cl',s,(x-.3,5.6,z),'cloud',None,(1.3,.4,.75))
for s in (-1,1):
    bm=bmesh.new(); g_=[[bm.verts.new((s*(.52+.34*u/24*(.8+.9*(v_/10-.35)**2)),-.10+.040*sin(u*1.5),-.72+1.55*v_/10)) for v_ in range(11)] for u in range(25)]
    for u in range(24):
        for v_ in range(10): bm.faces.new((g_[u][v_],g_[u+1][v_],g_[u+1][v_+1],g_[u][v_+1]))
    o=mesh('curt',bm,'curtain',(-1.35+s*.06,WY-.06,2.05)); k=o.modifiers.new('s','SOLIDIFY'); k.thickness=.02
cyl('rod',.025,2.1,(-1.35,WY-.16,2.90),'gold',rot=(0,pi/2,0))
# counter with cupboards, toaster, jars, pans
box('ct',(3.1,.66,.07),(-2.2,WY-.34,.93),'wood',bevel=.02); box('cb',(3.0,.56,.84),(-2.2,WY-.32,.46),'cab2',bevel=.02)
for i in range(4): x=-3.3+i*.74; box('dr',(.66,.05,.68),(x,WY-.62,.47),'cab2',bevel=.03); box('dr2',(.50,.03,.50),(x,WY-.645,.47),'cab2',bevel=.02); ball('kn',.028,(x+.24,WY-.69,.62),'gold')
t_=_emp('toaster',(-2.15,WY-.38,.965),None); box('ts',(.46,.26,.30),(0,0,.17),'red',t_,.09); box('ts2',(.34,.05,.02),(0,-.05,.318),'belt',t_,.005); box('ts3',(.34,.05,.02),(0,.05,.318),'belt',t_,.005); box('ts4',(.05,.06,.04),(.25,0,.20),'belt',t_,.01); box('ts5',(.40,.22,.04),(0,0,.02),'belt',t_,.01)
for i,(x,h,m) in enumerate(((-3.1,.30,'cream'),(-2.85,.24,'teal'),(-1.55,.26,'curtain'),(-1.32,.20,'red'),(-1.12,.16,'cream'))): cyl('jar',.085,h,(x,WY-.30,.965+h/2),m,bevel=.03); cyl('jl',.088,.04,(x,WY-.30,.965+h+.015),'wood2',bevel=.01)
box('shelf',(1.7,.26,.05),(.75,WY-.13,2.30),'wood',bevel=.015)
for i in range(7):
    x=.08+i*.21; h=(.24,.18,.28,.15,.22,.26,.17)[i]; m=('red','cream','teal','curtain','blue','cream','red')[i]; cyl('sj',.070,h,(x,WY-.14,2.325+h/2),m,bevel=.02,r2=(.05 if i%3==2 else None))
    if i%2==0: ball('sl',.035,(x,WY-.14,2.345+h),'gold')
box('pr',(1.5,.03,.03),(.75,WY-.12,2.02),'gold',bevel=.01)
for i,(x,r_) in enumerate(((.25,.14),(.68,.11),(1.05,.16))): cyl('ph',.012,.20,(x,WY-.14,1.90),'steel'); cyl('pan',r_,.05,(x,WY-.14,1.80-r_),'steel' if i%2 else 'belt',rot=(pi/2,0,0),bevel=.015)
# fridge, clock, plant
fr_=_emp('fridge',(2.15,WY-.42,0),None); box('f1',(.86,.72,1.25),(0,0,.66),'cream',fr_,.10); box('f2',(.86,.72,.52),(0,0,1.58),'cream',fr_,.10); box('fh',(.04,.06,.42),(-.33,-.39,.95),'steel',fr_,.015); box('fh2',(.04,.06,.20),(-.33,-.39,1.52),'steel',fr_,.015)
for x,z,m in ((.1,1.05,'red'),(.22,.9,'curtain'),(.05,1.62,'teal')): box('mg',(.11,.012,.14),(x,-.365,z),m,fr_,.004,rot=(0,random.uniform(-.2,.2),0))
cyl('ck',.24,.07,(2.15,WY-.04,2.45),'red',rot=(pi/2,0,0),bevel=.02); cyl('ck2',.19,.08,(2.15,WY-.045,2.45),'cream',rot=(pi/2,0,0),bevel=.01); box('ckh',(.02,.02,.13),(2.15,WY-.09,2.51),'belt'); box('ckm',(.10,.02,.02),(2.19,WY-.09,2.45),'belt')
cyl('pot',.15,.26,(1.35,WY-.35,.13),'pot',r2=.20)
for i in range(10): a=i*2.4; h=.5+.3*(i%3)/2; tube(f'lf{i}',[(1.35,WY-.35,.24),(1.35+cos(a)*.10,WY-.35+sin(a)*.08,.24+h*.7),(1.35+cos(a)*.36,WY-.35+sin(a)*.2,.24+h)],.045,'green',radii=[.4,1,.05])
# high wall pieces, seen in the ten-foot shots
for x,z,m in ((.55,3.35,'red'),(1.35,3.7,'curtain'),(-.35,3.55,'cream'),(-2.2,3.7,'teal')): cyl('hp',.21,.03,(x,WY-.03,z),m,rot=(pi/2,0,0),bevel=.01); cyl('hp2',.14,.035,(x,WY-.032,z),'cream' if m!='cream' else 'teal',rot=(pi/2,0,0),bevel=.01)
# pendant lamp
pl=_emp('pend',(0,0,4.4),None); cyl('pc',.008,2.1,(0,0,-1.05),'belt',pl); cyl('ps',.26,.20,(0,0,-2.18),'shade',pl,r2=.07,bevel=.02); ball('pb',.07,(0,0,-2.27),'bulb',pl)
# ================= table =================
TB=_emp('TB',(.75,.1,0),None); TP=_emp('TP',(0,0,.86),TB); box('top',(1.30,.80,.065),(0,0,-.033),'wood',TP,.025); box('apr',(1.08,.60,.09),(0,0,-.11),'wood2',TP,.015)
for i,(sx,sy) in enumerate(((-1,-1),(1,-1),(-1,1),(1,1))): l=_emp(f'lg{i}',(sx*.55,sy*.31,0),TB); cyl('lgm',.032,1,(0,0,.5),'wood2',l,r2=.046,bevel=.004)
def dish(par,loc,r=.17): e=_emp('dish',loc,par); cyl('d1',r*.62,.014,(0,0,.007),'cream',e,r2=r*.8,bevel=.004); torus('d2',r*.90,.013,(0,0,.020),'cream',e); cyl('d3',r*.84,.006,(0,0,.015),'cream',e); torus('d4',r*.90,.005,(0,0,.032),'blue',e); return e
PR=_emp('props',(0,0,0),TP); dish(PR,(.10,.02,0),.19); mg=_emp('mug',(.42,.16,0),PR); cyl('m1',.060,.13,(0,0,.065),'teal',mg,bevel=.012); torus('m2',.040,.012,(.068,0,.068),'teal',mg,rot=(pi/2,0,0)); cyl('m3',.050,.01,(0,0,.126),'wood2',mg)
BD=_emp('bdish',(.44,-.18,0),TP); dish(BD,(0,0,0),.16); BB=_emp('bblock',(0,0,.02),BD); box('bb',(.20,.095,.085),(0,0,.0425),'butter',BB,.014); 
KN=_emp('knife',(.12,-.26,.008),TP); box('k1',(.17,.022,.006),(-.10,0,0),'steel',KN,.003); box('k2',(.10,.024,.016),(.035,0,0),'wood2',KN,.006)
# ================= toast =================
def bread_poly(k=1):
    P_=[]
    for i in range(7): a=-pi/2-pi/2*i/6; P_.append((-.095+.025*cos(a),-.105+.025*sin(a)))
    for i in range(11): a=pi+.35-(pi/2+.25)*i/10; P_.append((-.075+.058*cos(a),.062+.056*sin(a)))
    P_+=[(-.03,.112),(0,.108),(.03,.112)]+[(-x,y) for x,y in reversed(P_)]
    return [(x*k,y*k) for x,y in P_]
TS_=1.25
def butter_poly():
    return [((.082+.012*sin(a*3+1)+.010*sin(a*5))*cos(a),(.078+.014*sin(a*4)+.008*cos(a*3))*sin(a)-.004) for a in [2*pi*i/36 for i in range(36)]]
_b=extr('crust',bread_poly(1),.034,'crust',None,(0,0,-9),.008); _c=extr('crumb',bread_poly(.90),.037,'toasted',None,(0,0,-9),.004); _u=extr('butterp',butter_poly(),.014,'butter',None,(0,0,-9),.0055); _k=extr('crumbt',bread_poly(.90),.003,'crumb',None,(0,0,-9),0)
for o in (_b,_c,_u,_k):                                       # bake the bevels once, so 100 slices share one light mesh
    dg=bpy.context.evaluated_depsgraph_get(); me_=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data=me_
def toast(n,butter=True,letter=None):
    e=_emp(n,(0,0,-9),None); e.rotation_mode='QUATERNION'; s=_emp(n+'s',(0,0,0),e); s.scale=(TS_,)*3
    inst(_b,s,(0,0,0)); inst(_c,s,(0,0,0)); inst(_k,s,(0,0,.0182))
    if butter: inst(_u,s,(0,0,.022))
    if letter:
        c=bpy.data.curves.new('B','FONT'); c.body=letter; c.size=.17; c.align_x='CENTER'; c.align_y='CENTER'; c.extrude=.005; c.bevel_depth=.0035; c.offset=.003; c.materials.append(M['jam']); o=_link(bpy.data.objects.new('B',c),s); o.location=(0,-.005,.023)
    return e
TT=toast('TT'); TBB=toast('TBB',False,'B'); G=[toast(f'g{i}') for i in range(6)]; RN=[toast(f'rn{i}') for i in range(100)]
def splat(n,seed):
    poly=[((.125+.050*sin(a*5+seed)+.030*sin(a*9+seed*2))*cos(a),(.120+.050*cos(a*4+seed)+.022*sin(a*7))*sin(a)) for a in [2*pi*i/64 for i in range(64)]]; e=_emp(n,(0,0,-9),None); extr('spm',poly,.012,'butter',e,(0,0,.004),.005)
    for i in range(7): a=i*.9+seed; r_=.20+.05*(i%3); ball('sd',.014+.006*(i%2),(r_*cos(a),r_*sin(a),.005),'butter',e,(1,1,.45),seg=14)
    return e
SP=[splat(f'sp{i}',i*1.7) for i in range(3)]
def chalk(n):
    e=_emp(n,(0,0,-9),None); c=bpy.data.curves.new(n,'CURVE'); c.dimensions='3D'; c.bevel_depth=.0085; c.bevel_resolution=3; s=c.splines.new('POLY'); P_=bread_poly(1.62); s.points.add(len(P_)-1)
    for p,(x,y) in zip(s.points,P_): p.co=(x+random.uniform(-.004,.004),y+random.uniform(-.004,.004),.004,1)
    s.use_cyclic_u=True; c.materials.append(M['chalk']); o=_link(bpy.data.objects.new(n+'c',c),e); O[n+'c']=o; return e
CH=[chalk(f'ch{i}') for i in range(6)]
def tent(n,t):
    e=_emp(n,(0,0,-9),None); prism('tn',[(-.055,0),(-.008,.15),(.008,.15),(.055,0)],.11,'marker',(0,0,0),e,(0,0,pi/2),.004); c=bpy.data.curves.new('n','FONT'); c.body=t; c.size=.11; c.align_x='CENTER'; c.align_y='CENTER'; c.extrude=.003; c.materials.append(M['belt']); o=_link(bpy.data.objects.new('n',c),e); o.location=(0,-.040,.066); o.rotation_euler=(pi/2-.33,0,0); return e
TN=[tent(f'tn{i}',str(i+1)) for i in range(6)]
# crime tape across the back
CT=_emp('tape',(0,1.75,1.02),None)
for i in range(44): prism('tp',[(0,0),(.11,0),(.16,.10),(.05,.10)],.006,'marker' if i%2 else 'belt',(-2.5+i*.11,.03*sin(i*.35),-.10*math.sin(pi*i/43)),CT,bevel=.001)
# umbrella, magnifier, catching plate
UM=_emp('umb',(0,0,-9),None); UM.rotation_mode='QUATERNION'; cyl('us',.011,1.05,(0,0,.32),'wood2',UM); tube('uh',[(0,0,-.20),(0,0,-.30),(.07,0,-.30),(.07,0,-.24)],.014,'wood2',UM)
bm=[bmesh.new(),bmesh.new()]
for i in range(8):
    for k in range(10):
        for j in range(6):
            q=[]
            for a_,b_ in ((k,j),(k,j+1),(k+1,j+1),(k+1,j)):
                r_=.66*a_/10; an=(i+b_/6)*pi/4; sag=(1-.07*(a_/10)**2*(1-abs(2*b_/6-1)**2)); q.append(bm[i%2].verts.new((r_*cos(an)*sag,r_*sin(an)*sag,.84-.30*(a_/10)**2.0)))
            try: bm[i%2].faces.new(q)
            except Exception: q=q[1:]; bm[i%2].faces.new(q)
for i in (0,1): bmesh.ops.remove_doubles(bm[i],verts=bm[i].verts,dist=1e-4); o=mesh(f'uc{i}',bm[i],('red','cream')[i],(0,0,0),UM); k=o.modifiers.new('s','SOLIDIFY'); k.thickness=.012
ball('ut',.022,(0,0,.86),'wood2',UM)
MG=_emp('mag',(0,0,-9),None); MG.rotation_mode='QUATERNION'; torus('mr',.085,.012,(0,0,0),'gold',MG,rot=(pi/2,0,0)); cyl('mh',.014,.16,(0,0,-.175),'wood2',MG,bevel=.004)
PT=_emp('plate',(0,0,-9),None); PT.rotation_mode='QUATERNION'; dish(PT,(0,0,0),.22)
TR=bpy.data.curves.new('trail','CURVE'); TR.dimensions='3D'; TR.bevel_depth=.012; TR.bevel_resolution=4; q=TR.splines.new('POLY'); q.points.add(39); TR.materials.append(M['trail']); TR.use_fill_caps=True; O['trail']=_link(bpy.data.objects.new('trail',TR)); O['trail'].location=(0,0,-9)
AH=_emp('arrow',(0,0,-9),None); prism('ahm',[(0,.075),(.055,-.02),(-.055,-.02)],.02,'trail',(0,0,0),AH,bevel=.004)
PF=[_emp(f'pf{i}',(0,0,-9),None) for i in range(16)]
for e in PF: [ball('pm',random.uniform(.025,.045),[random.uniform(-.04,.04) for _ in '123'],'puff',e,seg=14) for _ in range(4)]
# ================= light and camera =================
def area(n,loc,to,pw,size,col,spread=pi):
    d=bpy.data.lights.new(n,'AREA'); d.energy=pw; d.size=size; d.color=col; d.spread=spread; o=_link(bpy.data.objects.new(n,d)); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); O[n]=o
area('key',(-3.0,-4.2,4.0),(0,0,1.1),330,1.3,(1,.86,.68)); area('fill',(3.4,-4.2,1.8),(0,0,1.1),75,3,(.72,.82,1)); area('rim',(2.4,1.7,3.6),(-.2,-.1,1.3),230,1.0,(.72,.86,1),1.6); area('rim2',(-2.2,1.9,2.9),(-.3,0,1.4),170,.9,(1,.80,.52),1.6)
area('win',(-1.35,2.3,2.1),(-.6,-.8,.6),55,1.0,(.80,.92,1),2.2); area('bgl',(0,-.6,5.6),(0,2.6,2.4),120,2.5,(1,.90,.76))
d=bpy.data.lights.new('spot','SPOT'); d.energy=0; d.color=(1,.84,.58); d.spot_size=.85; d.spot_blend=.55; d.shadow_soft_size=.12; o=_link(bpy.data.objects.new('spot',d)); O['spot']=o
W_=S.world or bpy.data.worlds.new('w'); S.world=W_; W_.use_nodes=True; BG=next(x for x in W_.node_tree.nodes if x.type=='BACKGROUND'); BG.inputs[0].default_value=(.55,.52,.50,1); BG.inputs[1].default_value=.32
c=bpy.data.cameras.new('cam'); CAM=_link(bpy.data.objects.new('cam',c)); CAM.rotation_mode='QUATERNION'; S.camera=CAM; c.dof.use_dof=True
r=S.render; r.engine='BLENDER_EEVEE'; r.resolution_x,r.resolution_y=1080,1920; r.fps=30; r.use_motion_blur=True; r.motion_blur_shutter=.45
for a,v_ in (('taa_render_samples',32),('use_raytracing',True),('use_shadows',True),('shadow_ray_count',2),('shadow_step_count',6)): setattr(S.eevee,a,v_)
S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'; S.view_settings.exposure=.08
