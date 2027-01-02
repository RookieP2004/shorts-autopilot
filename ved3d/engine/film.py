"""Build one shot of a 3D film in its planned styles and render it.
blender -b -P film.py -- <film dir> <out dir> <shots, e.g. 0,3 or 0:20,0:40> <percent> <samples> [prev]
'prev' dresses the shot in the styles of the shot before it, for a style change that happens inside the picture."""
import sys,os,time,json
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); EN=ROOT+'/engine/'; AR=sys.argv[sys.argv.index('--')+1:]; FD,OUT,WH,PC,SM=AR[0],AR[1],AR[2],int(AR[3]),int(AR[4]); PREV='prev' in AR; SRC={}
def run(f): exec(compile(open(f,encoding='utf8').read(),f,'exec'),globals())
run(EN+'lib.py'); from mathutils.bvhtree import BVHTree; run(EN+'rig.py'); run(EN+'cast.py'); run(EN+'style3d.py'); run(EN+'shotkit.py'); run(ROOT+'/worlds/places.py'); run(EN+'ladder3d.py'); run(EN+'special.py'); clock(FD+'/timing.json'); PLAN={r['k']:r for r in json.load(open(FD+'/plan.json',encoding='utf8'))}
run(FD+'/shots.py'); os.makedirs(OUT,exist_ok=True); IN_BL=bpy.app.binary_path and 'python' not in os.path.basename(bpy.app.binary_path)
want={}
for x in WH.split(','):
    k_,*f_=x.split(':'); want.setdefault(int(k_),[]).extend([int(q) for q in f_[0].split('+')] if f_ else range(TI[int(k_)]['frames']))
def build(k):
    """characters + place + motion + light + styles for shot k"""
    global W,XC,O
    for c_ in [c for c in bpy.data.collections]: 
        for o in list(c_.objects): bpy.data.objects.remove(o,do_unlink=True)
        bpy.data.collections.remove(c_)
    for o in list(bpy.data.objects):
        if o is not CAM: bpy.data.objects.remove(o,do_unlink=True)
    CAM.animation_data_clear(); CAM.data.animation_data_clear(); CH.clear(); LASTP.clear(); USED.clear(); O={}; newmats(); d=SHOTS[k]; t0=time.time()
    W=load_world(ROOT+'/assets/places',d['place']) if d.get('place') else {}; XC=[]
    if d.get('cast'): load_cast(ROOT+'/assets/cast',d['cast'])
    S.frame_set(1); d['go'](k); O_={o for o in S.objects}; p=dict(PLAN[k]); pv=PLAN.get(k-1,{})
    if PREV: p.update({q:pv[q] for q in('cast','world','finish') if q in pv})
    if p.get('special') and not PREV:                        # a look the owner keeps: its own materials and light, nothing on top
        S.view_settings.exposure=0
        SPECIAL[p['special']](k,d); d.get('after',lambda k:None)(k); r=S.render; r.resolution_x,r.resolution_y=1080,1920; r.resolution_percentage=PC; r.image_settings.file_format='JPEG'; r.image_settings.quality=95; r.engine='CYCLES'; r.use_persistent_data=True
        c=S.cycles; c.samples=SM; c.use_adaptive_sampling=False; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.denoising_input_passes='RGB_ALBEDO_NORMAL'; c.max_bounces=3; c.diffuse_bounces=2; c.glossy_bounces=2; c.transmission_bounces=1; c.caustics_reflective=c.caustics_refractive=False; c.sample_clamp_indirect=3
        if IN_BL:
            pr=bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type='CUDA'; pr.get_devices(); c.device='GPU'; c.denoising_use_gpu=True
            for q in pr.devices: q.use=q.type=='CUDA'
        print('BUILT',k,'special',p['special'],round(time.time()-t0,1),flush=True); return 'S'
    pc=p.get('cast') or p['world']; pw=p['world']; fin=p.get('finish') or pw; C_=[o for n in d.get('cast',()) for o in CH[n]['all']]+[o for o in S.objects if o.get('hand')]; Cs={o.name for o in C_}; Wd=[o for o in S.objects if o.name not in Cs and o.type in('MESH','CURVE')]
    drawn=MED[pw['medium']]['eng']=='E' or (bool(C_) and MED[pc['medium']]['eng']=='E'); eng='E' if drawn else 'C'; ok=d.get('lights',['Daylight']); lt=fin['light'] if fin['light'] in ok else pw['light'] if pw['light'] in ok else ok[0]
    globals()['SUN']=tuple(Vector(LIGHT[lt][2]).normalized())
    for o in S.objects: o.hide_render=False
    if RUNG:
        dress(d.get('place'),k)
        for n in d.get('cast',()):
            if not drawn: C_+=strands(n)
        Cs={o.name for o in C_}; Wd=[o for o in S.objects if o.name not in Cs and o.type in('MESH','CURVE')]; unroll(C_); unroll(Wd)
    if C_: restyle(C_,pc['medium'],pc['pal'],pc['scale'],pc['tint']*.5); outline(C_,MED[pc['medium']]['line']*d.get('cl',1),pc['pal'])
    bg=[o for o in Wd if not o.get('sky')]; restyle(bg,pw['medium'],pw['pal'],pw['scale']*d.get('ws',1),pw['tint']); skies([o for o in Wd if o.get('sky')],pw['medium'],pw['pal'],pw['scale'])
    outline([o for o in bg if not o.get('sky')],MED[pw['medium']]['line']*d.get('wl',1),pw['pal']); light_rig(lt,d.get('lc',(0,0,1.2)),d.get('lz',1),eng=='E',d.get('sun',1),d.get('rim',1),d.get('key',1))
    hz=d.get('haze') or {'summit':(26,190,.60),'street':(14,75,.70),'section':(9,38,.62)}.get(d.get('place')); hc=next((n for m in mats([o for o in Wd if o.get('sky')]) for n in [m]),None)
    if hz and RUNG: haze(Wd,(*d.get('air',(.72,.84,.93)),1),*hz)
    if d.get('after'): d['after'](k)
    r=S.render; r.resolution_x,r.resolution_y=1080,1920; r.resolution_percentage=PC; r.image_settings.file_format='JPEG'; r.image_settings.quality=95; r.use_motion_blur=not d.get('noblur') and max(pc['step'],pw['step'])==1; r.motion_blur_shutter=.35; S.view_settings.view_transform='Standard' if eng=='E' else 'AgX'; S.view_settings.look='None' if eng=='E' else 'AgX - Medium High Contrast'
    if eng=='C' : S.view_settings.exposure+=.35
    r.engine='CYCLES'; c=S.cycles; allE=drawn and MED[pw['medium']]['eng']=='E' and (not C_ or MED[pc['medium']]['eng']=='E'); c.samples=SM*(2 if allE else 1); c.use_adaptive_sampling=False; c.use_denoising=not allE; c.max_bounces=5; c.diffuse_bounces=2; c.glossy_bounces=2; c.transmission_bounces=4; c.transparent_max_bounces=12; c.caustics_reflective=c.caustics_refractive=False; c.sample_clamp_indirect=3; r.use_persistent_data=True
    if IN_BL:
        pr=bpy.context.preferences.addons['cycles'].preferences; DV='CUDA' if drawn or RUNG else 'OPTIX'; pr.compute_device_type=DV; pr.get_devices()
        for q in pr.devices: q.use=q.type==DV
        c.device='GPU'; c.denoiser='OPENIMAGEDENOISE' if drawn or RUNG else 'OPTIX'; c.denoising_use_gpu=True   # drawn styles shoot shadow rays inside materials: CUDA has that ready, OptiX stalls on it
    print('BUILT',k,eng,lt,pc['medium'],pw['medium'],round(time.time()-t0,1),flush=True); return eng
if __name__=='__main__':
    for k,fs in want.items():
        nm=lambda f:os.path.join(OUT,f"s{k:02d}{'p' if PREV else ''}_{f:03d}.jpg"); fs=[f for f in fs if not os.path.exists(nm(f))]
        if not fs: continue
        build(k)
        for f in fs: t0=time.time(); S.frame_set(BASE[k]+f); S.render.filepath=nm(f)+'.tmp.jpg'; bpy.ops.render.render(write_still=True); os.replace(nm(f)+'.tmp.jpg',nm(f)); print('DONE',k,f,round(time.time()-t0,1),flush=True)
