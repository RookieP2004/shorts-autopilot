"""The saved cast. build_cast() sculpts everyone once and saves assets/cast.blend; load_cast() just loads it."""
import json,os
SKINS={'a':('#E7A878','#2A2022','#DE8467'),'b':('#8A5638','#1E1614','#A85C44'),'c':('#F0C3A0','#5A4030','#E58E78'),'d':('#C98A5C','#2A1C16','#C06A50'),'e':('#5E3A28','#15100E','#7E4434')}
def spec(sk,hair,beard=0,**k): s=SKINS[sk]; return dict(skin=s[0],fade=s[1],blush=s[2],hair=hair,beard=beard,**k)
CAST={
 'ved':   dict(spec('a','quiff',1,ved=1),mats={}),
 'maya':  dict(spec('b','bun',brow=.62,extra=('apron',)),mats={'hair':'#1C1416','shirt':'#E8743B','shirt2':'#C95A28','trou':'#3D4C7A','apron':'#F3E6CC','shoe':'#7A3B2A'}),
 'otto':  dict(spec('c','bald',1,brow=1.1,extra=('glasses','cap')),mats={'hair':'#C9C2B8','beard':'#D8D2C8','shirt':'#5E8FA8','shirt2':'#47748C','trou':'#6B5B4A','hatc':'#8A5A3A','hat2':'#5A3A26'}),
 'lin':   dict(spec('c','bob',brow=.55),mats={'hair':'#2B1A18','shirt':'#F2C445','shirt2':'#D8A628','trou':'#2F6B66','shoe':'#D9483B'}),
 'samir': dict(spec('d','curly',0,mous=1),mats={'hair':'#20130F','beard':'#20130F','shirt':'#4FA36B','shirt2':'#3B8654','trou':'#3A3340'}),
 'tenzin':dict(spec('d','short',0,brow=.9,extra=('beanie','scarf')),mats={'hair':'#17120F','shirt':'#B8342F','shirt2':'#932621','trou':'#2F3A4A','hatc':'#2F6FA8','hat2':'#F0E2C0','scarf':'#F0B43A'}),
 'ada':   dict(spec('e','bun',brow=.6,extra=('glasses',)),mats={'hair':'#120D0C','shirt':'#8C6BC8','shirt2':'#7353AE','trou':'#E9DCC2','shoe':'#3A2A4A'}),
}
EXTRA_M={'hatc':'#8A5A3A','hat2':'#F0E2C0','scarf':'#F0B43A','apron':'#F3E6CC'}
def build_char(n):
    global O,SPEC,M,tree,MY,R
    base=dict(M); SPEC=CAST[n]; O={}; old=set(bpy.data.objects); oldm=set(bpy.data.materials)
    hx={**EXTRA_M,**SPEC['mats']}
    for k in ('skin','skin2','lid','lip'):
        s=Vector(lin(SPEC['skin'])[:3]); q={'skin':1,'skin2':.97,'lid':.80,'lip':.72}[k]; c=[min(1,x*q) for x in s]; h='#%02X%02X%02X'%tuple(int(round(255*((x*12.92) if x<=.0031308 else 1.055*x**(1/2.4)-.055))) for x in c)
        if k=='skin2' and n=='ved': h='#E2A173'
        hx[k]=h
    for k,h in hx.items():
        src=base.get(k); M[k]=mat(k,h,src['rough'] if src else .8,.3 if not src else .12,10,.10,(src['sss'] if src else 0),0,.25 if k in('hair','shoe') else 0,'Col' if k=='skin' else None)
    exec(compile(SRC['ved'],'ved.py','exec'),globals())
    new=[o for o in bpy.data.objects if o not in old]
    CH[n]=dict(O=O,tree=tree,MY=MY,all=new)
    col=bpy.data.collections.new('cast_'+n); S.collection.children.link(col)
    for o in new: 
        for c in list(o.users_collection): c.objects.unlink(o)
        col.objects.link(o)
    M=base
def save_cast(path):
    man={}
    for n,c in CH.items():
        for k,o in c['O'].items(): o.name=f'{n}.{k}'
        man[n]={k:o.name for k,o in c['O'].items()}
    for n in CH:
        for m in {sl.material for o in CH[n]['all'] if o.data and hasattr(o.data,'materials') for sl in o.material_slots if sl.material}:
            if '|' not in m.name: m.name=f'{n}|{m.name.split(".")[0]}'
    os.makedirs(path,exist_ok=True)
    for n in CH: t=bpy.data.texts.new('man_'+n); t.write(json.dumps(man[n])); bpy.data.libraries.write(os.path.join(path,n+'.blend'),{bpy.data.collections[f'cast_{n}'],t},compress=True)   # one file per person
def load_cast(path,names=('ved',)):
    """append the saved characters (no sculpting); returns nothing, fills CH"""
    for n in names:
        with bpy.data.libraries.load(os.path.join(path,n+'.blend')) as (src,dst): dst.collections=['cast_'+n]; dst.texts=['man_'+n]
        man={n:json.loads(next(t for t in bpy.data.texts if t.name.startswith('man_'+n)).as_string())}
        col=next(c for c in bpy.data.collections if c.name==f'cast_{n}'); S.collection.children.link(col); by={o.name:o for o in col.objects}
        o_={k:by[v] for k,v in man[n].items() if v in by}; sk=o_['skin'].data; b=sk.shape_keys.key_blocks['Basis'].data if sk.shape_keys else sk.vertices
        t=BVHTree.FromPolygons([v.co[:] for v in b],[p.vertices[:] for p in sk.polygons]); CH[n]=dict(O=o_,tree=t,all=list(col.objects),MY=0); use(n); CH[n]['MY']=fy(0,-.137); use(n)
