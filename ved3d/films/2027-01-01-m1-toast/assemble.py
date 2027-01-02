import os,sys,time
D_=os.path.dirname(os.path.abspath(__file__)) if '__file__' in globals() else r"C:\Users\Sujal Chandel\Videos\Moon Moves Out\Ved Toast"
t0=time.time()
for n in ('lib.py','ved.py','rig.py','kitchen.py','shots.py'): exec(compile(open(os.path.join(D_,n),encoding='utf8').read(),n,'exec'),globals()); print('OK',n,round(time.time()-t0,1),flush=True)
json.dump({'base':BASE,'frames':[s['frames'] for s in TI]},open(os.path.join(D_,'map.json'),'w'))
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(D_,'ved_toast.blend')); print('SAVED',round(time.time()-t0,1),flush=True)
