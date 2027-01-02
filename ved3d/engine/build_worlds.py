"""Save reusable places: blender -b -P build_worlds.py -- <name> [<name> ...]   (no name = only the ones not saved yet; 'all' = rebuild)"""
import os,json,sys
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); D3=ROOT+'/assets/places'; os.makedirs(D3,exist_ok=True); WANT_=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
for f in ('engine/lib.py','worlds/places.py'): exec(compile(open(os.path.join(ROOT,f),encoding='utf8').read(),f,'exec'),globals())
for n in (list(PLACES) if WANT_==['all'] else WANT_ or [n for n in PLACES if not os.path.exists(f'{D3}/{n}.blend')]): save_world(n,D3)
