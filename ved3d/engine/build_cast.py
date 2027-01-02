import sys,os,time
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); EN=ROOT+'/engine/'; t0=time.time(); SRC={}
def run(f): exec(compile(open(f,encoding='utf8').read(),f,'exec'),globals())
run(EN+'lib.py'); from mathutils.bvhtree import BVHTree; run(EN+'rig.py'); run(EN+'cast.py'); SRC['ved']=open(EN+'ved.py',encoding='utf8').read()
for n_ in CAST: build_char(n_); print('CAST',n_,round(time.time()-t0,1),flush=True)
save_cast(ROOT+'/assets/cast'); print('SAVED')
