"""proof sheet: Ved and a small piece of mountain in every medium.  blender -b -P proof.py -- outdir [names]"""
import sys,os,time
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); EN=ROOT+'/engine/'; SRC={}; ARG=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['/tmp/proof']
def run(f): exec(compile(open(f,encoding='utf8').read(),f,'exec'),globals())
run(EN+'lib.py'); from mathutils.bvhtree import BVHTree; run(EN+'rig.py'); run(EN+'cast.py'); run(EN+'style3d.py'); import json,os; WM=dict(M); load_cast(ROOT+'/assets/cast',('ved',)); M=WM; VO=O
q_=FACE['sly']; pose(dict(hip=V3((0,0,.90)),hipr=(0,0,.12),ch=(.03,0,.05),hd=(.02,.06,-.10),fL=(V3((-.12,0,0)),-.18,0),fR=(V3((.12,0,0)),.18,0),hL=(V3((-.30,-.32,1.18)),V3((.4,.9,.3)),V3((.3,-.2,1)),CUR['open'],V3((-.8,.3,-.8))),hR=(V3((.36,-.10,.95)),V3((-1,.2,0)),None,CUR['relax'],V3((.6,1,0))),brL=q_[0],brR=q_[1],lidL=(q_[2],q_[3]),lidR=(q_[2],q_[3]),look=(0,0),mouth=(.3,1.1,q_[4]),tilt=0),1)
S.frame_set(1); O={}
bm=bmesh.new(); bmesh.ops.create_grid(bm,x_segments=160,y_segments=160,size=4)
for v in bm.verts: v.co.z=max(0,(v.co.y-.5))*.95*(.55+.75*noise.noise(v.co*1.1)+.35*noise.noise(v.co*3.1))+.05*noise.noise(v.co*5)
g_=mesh('gr',bm,'green'); [g_.data.materials.append(M['cream'])]
for p in g_.data.polygons: p.material_index=1 if p.center.z>1.15+.25*noise.noise(p.center*3) else 0
bm=bmesh.new(); bmesh.ops.create_grid(bm,x_segments=1,y_segments=1,size=14); sk_=mesh('sky',bm,'sky',(0,7,4),rot=(pi/2,0,0)); hs_=box('house',(.5,.5,.5),(.95,.55,.3),'red'); prism('roof',[(-.36,0),(0,.32),(.36,0)],.62,'wood2',(.95,.55,.55)); WOBJ=list(O.values())
def area(n,loc,to,pw,size,col):
    d=bpy.data.lights.new(n,'AREA'); d.energy=pw; d.size=size; d.color=col; o=_link(bpy.data.objects.new(n,d)); o.location=loc; o.rotation_euler=(Vector(to)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
area('key',(-3,-4.4,4.2),(0,0,1.2),330,1.3,(1,.90,.76)); area('fill',(3.4,-4.2,1.8),(0,0,1.1),75,3,(.72,.82,1)); area('rim',(2.2,1.0,3.4),(0,0,1.4),170,1,(.75,.88,1))
W_=S.world or bpy.data.worlds.new('w'); S.world=W_; W_.use_nodes=True; BG=next(x for x in W_.node_tree.nodes if x.type=='BACKGROUND'); BG.inputs[0].default_value=(.55,.52,.50,1); BG.inputs[1].default_value=.35
c=bpy.data.cameras.new('cam'); cam_=_link(bpy.data.objects.new('cam',c)); S.camera=cam_; cam_.location=(0,-3.9,1.5); cam_.rotation_euler=(Vector((.18,0,1.42))-cam_.location).to_track_quat('-Z','Y').to_euler(); c.lens=62
r=S.render; r.resolution_x,r.resolution_y=300,360; r.image_settings.file_format='JPEG'; r.image_settings.quality=92; r.use_motion_blur=False; r.engine='CYCLES'; S.cycles.samples=10; S.cycles.use_denoising=True; S.cycles.max_bounces=4; S.cycles.use_adaptive_sampling=False; _l=bpy.data.lights.new('sun','SUN'); _l.energy=1.6; _l.angle=.05; _s=_link(bpy.data.objects.new('sun',_l)); SUN=tuple(Vector((-3,-4.4,4.2)).normalized()); _s.rotation_euler=(-Vector(SUN)).to_track_quat('-Z','Y').to_euler()
S.view_settings.view_transform='Standard'; os.makedirs(ARG[0],exist_ok=True); CA=CH['ved']['all']; NM={o:len(o.data.materials) for o in CA+WOBJ if o.data and hasattr(o.data,'materials')}
for i,n in enumerate(MED):
    if len(ARG)>1 and n not in ARG[1].split(','): continue
    for o,k_ in NM.items():
        for m_ in list(o.modifiers):
            if m_.name in('ink','fac','vox','wir'): o.modifiers.remove(m_)
        while len(o.data.materials)>k_: o.data.materials.pop()
    t0=time.time(); k_=restyle(CA,n if MED[n]['hero'] else 'clay','Orange'); restyle(WOBJ,n,'Orange'); E_=k_['eng']=='E' or MED[n]['eng']=='E'
    S.view_settings.view_transform='Standard' if E_ else 'AgX'; S.view_settings.look='None' if E_ else 'AgX - Medium High Contrast'; S.view_settings.exposure=0 if E_ else .15
    for o_ in WOBJ:
        if o_.name.startswith('sky'): skies([o_],n,'Orange',1)
    outline(CA+WOBJ,MED[n]['line']); r.filepath=os.path.join(ARG[0],f'{i:02d}_{n}.jpg'); bpy.ops.render.render(write_still=True); print('P',n,round(time.time()-t0,1),flush=True)
