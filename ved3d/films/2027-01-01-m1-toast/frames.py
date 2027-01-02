# blender -b ved_toast.blend -P frames.py -- outdir percent samples  k:f,k:f... | all
import bpy,sys,os,json
a=sys.argv[sys.argv.index('--')+1:]; out,pc,sm,what=a[0],int(a[1]),int(a[2]),a[3]; D_=os.path.dirname(bpy.data.filepath); m=json.load(open(os.path.join(D_,'map.json'))); S=bpy.context.scene; r=S.render; os.makedirs(out,exist_ok=True)
r.resolution_percentage=pc; r.engine='CYCLES'; c=S.cycles
pr=bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type='OPTIX'; pr.get_devices()
for d in pr.devices: d.use=(d.type=='OPTIX')
c.device='GPU'; c.samples=sm; c.use_adaptive_sampling=False; c.use_denoising=True; c.denoiser='OPTIX'; c.max_bounces=3; c.diffuse_bounces=2; c.glossy_bounces=2; c.transmission_bounces=1; c.caustics_reflective=c.caustics_refractive=False; c.sample_clamp_indirect=3; r.use_persistent_data=True; r.use_motion_blur=True; r.motion_blur_shutter=.35
print('DEV',[(d.name,d.use) for d in pr.devices],flush=True)
r.image_settings.file_format='JPEG'; r.image_settings.quality=95
jobs=[(k,f) for k,n in enumerate(m['frames']) for f in range(n)] if what=='all' else [(k,f) for k in map(int,what[1:].split('+')) for f in range(m['frames'][k])] if what[0]=='s' else [tuple(map(int,x.split(':'))) for x in what.split(',')]
for k,f in jobs:
    p=os.path.join(out,f's{k:02d}_{f:03d}.jpg')
    if os.path.exists(p): continue
    import time; t=time.time(); S.frame_set(m['base'][k]+f); r.filepath=p+'.tmp.jpg'; bpy.ops.render.render(write_still=True); os.replace(p+'.tmp.jpg',p); print('DONE',k,f,round(time.time()-t,1),flush=True)
