import bpy, bmesh, math, random
from math import sin, cos, pi, sqrt
from mathutils import Vector, Matrix, noise
random.seed(4)
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
for coll in (bpy.data.meshes, bpy.data.curves, bpy.data.materials, bpy.data.lights, bpy.data.cameras, bpy.data.actions):
    for d in list(coll): coll.remove(d)
S = bpy.context.scene
S.timeline_markers.clear()
O = {}
def lin(h):
    c=[int(h[i:i+2],16)/255 for i in (1,3,5)]
    return tuple(v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in c)+(1,)
def mat(n, hx, rough=.55, bump=.12, scale=9, var=.16, sss=0, emit=0, coat=0, attr=None, metal=0):
    m=bpy.data.materials.new(n); m['hx']=hx; m['rough']=rough; m['emit']=emit; m['metal']=metal; m['attr']=attr or ''; m['sss']=sss; m.use_nodes=True; N=m.node_tree.nodes; L=m.node_tree.links
    b=next(x for x in N if x.type=='BSDF_PRINCIPLED'); I=b.inputs
    I['Roughness'].default_value=rough; I['Metallic'].default_value=metal
    if coat: I['Coat Weight'].default_value=coat
    if sss: I['Subsurface Weight'].default_value=sss; I['Subsurface Radius'].default_value=(.12,.07,.05); I['Subsurface Scale'].default_value=.5
    tc=N.new('ShaderNodeTexCoord'); nz=N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=scale; nz.inputs['Detail'].default_value=5
    L.new(tc.outputs['Object'],nz.inputs['Vector'])
    hsv=N.new('ShaderNodeHueSaturation'); hsv.inputs['Color'].default_value=lin(hx)
    if attr:
        a=N.new('ShaderNodeAttribute'); a.attribute_name=attr; L.new(a.outputs['Color'],hsv.inputs['Color'])
    mr=N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value=.3; mr.inputs['From Max'].default_value=.7
    mr.inputs['To Min'].default_value=1-var; mr.inputs['To Max'].default_value=1+var*.7
    L.new(nz.outputs[0],mr.inputs['Value']); L.new(mr.outputs[0],hsv.inputs['Value']); L.new(hsv.outputs[0],I['Base Color'])
    if emit: I['Emission Strength'].default_value=emit; L.new(hsv.outputs[0],I['Emission Color'])
    if bump:
        n2=N.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=scale*4; n2.inputs['Detail'].default_value=6
        L.new(tc.outputs['Object'],n2.inputs['Vector'])
        bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; bp.inputs['Distance'].default_value=.03
        L.new(n2.outputs[0],bp.inputs['Height']); L.new(bp.outputs[0],I['Normal'])
    return m
M={}
for a in [('skin','#E7A878',.5,.10,10,.05,.22,0,.05,'Col'),('skin2','#E2A173',.5,.10,10,.05,.22,0,.05),('lid','#CF8E62',.5,.08,10,.05,.2),('hair','#17171F',.42,.12,18,.3,0,0,.25),('beard','#1B1718',.70,.35,34,.35),
 ('white','#FBF8F2',.12,0,3,.02,0,0,1),('iris','#5A3318',.2,0,30,.35,0,0,1),('black','#0C0A0E',.15,0,3,0,0,0,1),('glint','#FFFFFF',.1,0,3,0,0,3),('mouth','#3B0F16',.5,0),('tongue','#C85A5E',.4,.1),('lip','#C27F6C',.45,.08),('teeth','#F6F1E6',.25,0),
 ('shirt','#F1F0EC',.78,.22,16,.05),('shirt2','#DADDE6',.8,.2,16,.05),('trou','#22252E',.72,.3,18,.2),('belt','#121216',.4,.1,8,.1,0,0,.3),('shoe','#16161B',.22,.05,6,.15,0,0,.7),('sole','#3A2A20',.7),('gold','#E0A93C',.25,.03,8,.08,0,0,0,None,.9),('strap','#3A2A20',.6,.2),('steel','#C9CDD2',.25,.03,8,.06,0,0,0,None,.9),
 ('wall','#4F8189',.9,.25,2.2,.10),('wall2','#EFE2C4',.75,.15,4,.06),('cab','#F0E3C6',.55,.12,4,.06),('cab2','#2F5F68',.55,.12,4,.1),('wood','#A9683A',.45,.25,3,.25),('wood2','#7C4526',.5,.25,3,.25),('tileA','#EFE3CB',.35,.06,5,.08,0,0,.25),('tileB','#D08A55',.35,.06,5,.1,0,0,.25),
 ('red','#D4513C',.4,.1,8,.1,0,0,.4),('teal','#3E8C88',.45,.1,8,.1),('blue','#3F63B0',.5,.1,8,.1),('green','#5F9A55',.6,.2),('pot','#E2784C',.7),('cream','#F6EBD2',.7,.15),('curtain','#F2C14E',.9,.35,10,.1),('glass','#CFE9EE',.05,0,3,.02,0,.25,1),('sky','#9FD6F0',1,0,1,.15,0,1.5),('cloud','#FFFFFF',1,0,1,0,0,1.6),('shade','#F2B33D',.5,.05,6,.06),('bulb','#FFE9B8',1,0,3,0,0,9),
 ('crumb','#E9B566',.9,.7,26,.18),('toasted','#B9743A',.9,.8,22,.3),('crust','#7A4218',.85,.5,14,.2),('butter','#FFB400',.22,.06,6,.05,.3,0,.8),('jam','#C2253A',.25,.1,6,.1,.2,0,.8),('chalk','#FDFDFD',1,.6,30,.1,0,.35),('marker','#F4C531',.5,.05),('puff','#F2E4C8',1,.3,6,.06),('trail','#FFC93C',1,0,3,0,0,4)]:
    a=list(a)+[None]*(11-len(a)); n,hx,ro,bu,sc,va,ss,em,co,at,me=a
    M[n]=mat(n,hx,ro if ro is not None else .55,bu or 0,sc or 9,va if va is not None else .12,ss or 0,em or 0,co or 0,at,me or 0)
E0=lambda n,loc=(0,0,0),par=None: _emp(n,loc,par)
def _link(o,par=None):
    S.collection.objects.link(o)
    if par: o.parent=par
    return o
def _emp(n,loc,par):
    o=_link(bpy.data.objects.new(n,None),par); o.location=loc; o.empty_display_size=.1; O[n]=o; o.rotation_mode='XYZ'; return o
def mesh(n,bm,m,loc=(0,0,0),par=None,scale=(1,1,1),rot=(0,0,0),bevel=0,sub=0):
    me=bpy.data.meshes.new(n); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth=True
    for q in (m if isinstance(m,(list,tuple)) else [m]): me.materials.append(M[q] if isinstance(q,str) else q)
    o=_link(bpy.data.objects.new(n,me),par); o.location=loc; o.scale=scale; o.rotation_euler=rot; O[n]=o
    if bevel:
        b=o.modifiers.new('b','BEVEL'); b.width=bevel; b.segments=4; b.limit_method='ANGLE'; b.angle_limit=.6
        o.modifiers.new('wn','WEIGHTED_NORMAL')
    if sub: s=o.modifiers.new('s','SUBSURF'); s.levels=s.render_levels=sub
    return o
def ball(n,r,loc,m,par=None,scale=(1,1,1),rot=(0,0,0),seg=40):
    bm=bmesh.new(); bmesh.ops.create_uvsphere(bm,u_segments=seg,v_segments=seg//2,radius=r); return mesh(n,bm,m,loc,par,scale,rot)
def box(n,size,loc,m,par=None,bevel=.02,rot=(0,0,0)):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1); bmesh.ops.scale(bm,vec=size,verts=bm.verts); return mesh(n,bm,m,loc,par,rot=rot,bevel=bevel)
def cyl(n,r,h,loc,m,par=None,r2=None,rot=(0,0,0),bevel=.01,seg=48):
    bm=bmesh.new(); bmesh.ops.create_cone(bm,cap_ends=True,segments=seg,radius1=r,radius2=r if r2 is None else r2,depth=h); return mesh(n,bm,m,loc,par,rot=rot,bevel=bevel)
def torus(n,R,r,loc,m,par=None,rot=(0,0,0),scale=(1,1,1),a=64,b=16):
    bm=bmesh.new(); vs=[[bm.verts.new(((R+r*cos(2*pi*j/b))*cos(2*pi*i/a),(R+r*cos(2*pi*j/b))*sin(2*pi*i/a),r*sin(2*pi*j/b))) for j in range(b)] for i in range(a)]
    for i in range(a):
        for j in range(b): bm.faces.new((vs[i][j],vs[(i+1)%a][j],vs[(i+1)%a][(j+1)%b],vs[i][(j+1)%b]))
    return mesh(n,bm,m,loc,par,scale,rot)
def tube(n,pts,r,m,par=None,radii=None):
    c=bpy.data.curves.new(n,'CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.bevel_resolution=8; c.use_fill_caps=True; c.resolution_u=14
    s=c.splines.new('NURBS'); s.points.add(len(pts)-1); s.order_u=3; s.use_endpoint_u=True
    for i,p in enumerate(pts): s.points[i].co=(*p,1); s.points[i].radius=radii[i] if radii else 1
    c.materials.append(M[m]); O[n]=_link(bpy.data.objects.new(n,c),par); return O[n]
def prism(n,poly,t,m,loc=(0,0,0),par=None,rot=(0,0,0),bevel=.03,scale=(1,1,1)):   # outline in x,z
    bm=bmesh.new(); f=bm.faces.new([bm.verts.new((x,-t/2,z)) for x,z in poly])
    r=bmesh.ops.extrude_face_region(bm,geom=[f]); bmesh.ops.translate(bm,vec=(0,t,0),verts=[v for v in r['geom'] if isinstance(v,bmesh.types.BMVert)])
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); return mesh(n,bm,m,loc,par,scale,rot,bevel)
star=lambda R,r,k=5:[((R if i%2==0 else r)*sin(pi*i/k),(R if i%2==0 else r)*cos(pi*i/k)) for i in range(2*k)]
