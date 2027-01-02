"""The ten-keyword ladder (docs/keyword-ladder-3d.md) as code that really runs on every shot, one rung at a time.
RUNG holds the rungs that are on; film.py LADDER=1-4 stops after rung 4, which is how the ladder sheet is made.
1 noise displacement  2 procedural modelling  3 instanced detail  4 PBR materials  5 shadow and contact  6 water
7 volumetric light  8 sky lighting  9 particles  10 bloom + colour grade (finish.py)
The rule it serves (owner, 2027-01-02): nothing may look like smooth plastic or glass unless it IS glass."""
import os,random,math
def _order(t):
    out=set()
    for p in t.split(','): a,_,b=p.partition('-'); out|=set(range(int(a),int(b or a)+1))
    return out
RUNG=_order(os.environ.get('LADDER','1-10'))
GLOSSY={'black','merc','steel','gold','window','bubble','icec','glass','glint','white','iris'}         # the only things allowed to shine like new
CLEAR={'bubble','icec','glass'}                                                                      # the only things allowed to be see-through
KIND={'skin':'skin','skin2':'skin','lid':'skin','lip':'skin','shirt':'weave','shirt2':'weave','apron':'canvas','trou':'denim','curtain':'canvas','hair':'hair','beard':'beard','scarf':'rib','hat2':'rib','hatc':'rib','towel':'terry','land':'land','snow':'snow','cloudw':'cloud','rock':'land',
 'wood':'wood','wood2':'wood','trunk':'bark','panel':'wood','leaf':'leaf','plasterA':'plaster','plasterB':'plaster','plasterC':'plaster','plasterD':'plaster','brick':'brick','walkway':'slab','steelb':'brushed','steel':'brushed','gold':'brushed','stripeA':'canvas','stripeB':'canvas','red':'canvas','teal':'canvas','blue':'canvas','belt':'leather','strap':'leather','shoe':'leather','sole':'leather','sunb':'fire','sunh':'fire','window':'pane','hot':'scuff','cold':'scuff'}
base_=lambda m:m.name.split('|')[-1].split('.')[0].split('~')[0]
def unroll(objs):
    """limbs and straps are curves: give them their own copy of the material, mapped along the limb, so cloth and skin move with it and never swim"""
    done={}
    for o in objs:
        if o.type!='CURVE' or not len(o.data.materials): continue
        for i,m in enumerate(o.data.materials):
            if not m or '~' in m.name or m.name.startswith('INK'): continue
            r=max(.004,o.data.bevel_depth); k=(m.name,round(r,3))
            if k not in done:
                c=m.copy(); c.name=m.name.split('.')[0]+f'~{len(done)}'; c['curve']=1; c['r']=r; pts=[p.co.to_3d() for s in o.data.splines for p in s.points]; c['len']=max(.05,sum((b-a).length for a,b in zip(pts,pts[1:])),r*7); done[k]=c
            o.data.materials[i]=done[k]
INKED=False
_restyle=restyle
def restyle(objs,med,*a,**k):
    global INKED
    INKED=MED[med]['eng']=='E'; return _restyle(objs,med,*a,**k)                     # drawn styles get contact shadow from their ink, not from AO (the outline shell would darken everything)
def real(s):
    """what the thing is made of in real life; the art style is then put on top of this, never on bare plastic"""
    m=s.m; b=base_(m); k=KIND.get(b,'scuff'); s.kind=k; s.base=b; s.hs=[]; s.rv=None; s.floor=.05 if b in GLOSSY else .38
    if m.get('curve'):
        uv=s.xyz(s.tc.outputs['UV']); r,L=m['r'],m['len']; a=s.ma('MULTIPLY',uv[1],2*math.pi); c=s.n('ShaderNodeCombineXYZ'); s.l(s.ma('MULTIPLY',s.ma('COSINE',a),r),c.inputs[0]); s.l(s.ma('MULTIPLY',s.ma('SINE',a),r),c.inputs[1]); s.l(s.ma('MULTIPLY',uv[0],L),c.inputs[2]); s.obj=c.outputs[0]; U,V=s.ma('MULTIPLY',uv[1],2*math.pi*r),s.ma('MULTIPLY',uv[0],L); s.seam=uv[1]
    else: q=s.xyz(s.obj); U,V=s.ma('ADD',q[0],s.ma('MULTIPLY',q[1],.7)),q[2]; s.seam=None
    o=s.obj; cd=s.n('ShaderNodeCameraData'); near=s.ss(cd.outputs['View Distance'],8.5,3.2)                     # the finest threads fade with distance, so nothing shimmers
    def st(x,y,z): mp=s.n('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(x,y,z); s.l(o,mp.inputs[0]); return mp.outputs[0]
    def sh(c,f): s.col=s.mix(s.col,c,f)                                    # colour change, f is a socket or number
    mul=lambda f:s.ma('MULTIPLY',f[0],f[1]); H=s.hs.append; D1=1 in RUNG; P=4 in RUNG; dk=(.02,.015,.02,1)
    bw=s.n('ShaderNodeRGBToBW'); s.l(s.col,bw.inputs[0]); lum=bw.outputs[0]
    if k=='skin':
        if D1: H((s.noise(17,5),.22,.010)); H((s.ma('MULTIPLY',s.vor(150,'SMOOTH_F1').outputs[0],near),.30,.0022))
        if P: sh((.62,.16,.10,1),mul((s.ss(s.noise(7,4,None,.6),.46,.72),.24))); sh(dk,mul((s.ss(s.noise(70,6),.50,.78),.16))); s.rv=s.noise(24,6)
    elif k in('weave','canvas','denim'):
        f=2*math.pi/(.0100 if k=='weave' else .015 if k=='canvas' else .0105)*(1 if m.get('curve') or '|' not in m.name or m.name.split('|')[0] in CAST else .55)
        w=s.ma('MULTIPLY',s.ma('SINE',s.ma('MULTIPLY',U,f)),s.ma('SINE',s.ma('MULTIPLY',V,f))) if k!='denim' else s.ma('SINE',s.ma('MULTIPLY',s.ma('ADD',U,V),f))
        fold=s.ma('ABSOLUTE',s.ma('SUBTRACT',s.noise(1,3,st(5.5,5.5,9),1.1),.5))
        if D1: H((fold,.85 if k!='canvas' else .35,.085)); H((s.noise(38,5),.25,.006))
        w=s.ma('MULTIPLY',w,near)
        if 3 in RUNG: H((w,.55,.0030)); H((s.ma('MULTIPLY',s.noise(420,2),near),.35,.0015))
        if P:
            sh(dk,mul((s.ss(w,.25,-.9),.20 if k!='denim' else .30))); sh(dk,mul((s.ss(s.noise(3.2,6,None,.8),.52,.80),.20 if k!='weave' else .07)));
            if k=='denim': sh((.42,.46,.56,1),mul((s.ss(s.noise(260,3),.55,.72),.20))); sh((.30,.34,.44,1),mul((s.ss(s.noise(4,4),.50,.75),.28)))
            s.rv=s.noise(30,5); s.floor=.72
        if 2 in RUNG and s.seam is not None and b in('trou','shirt'):
            d=s.ma('ABSOLUTE',s.ma('SUBTRACT',s.seam,.25)); ln=s.ma('LESS_THAN',d,.006); ti=s.ma('MULTIPLY',s.ma('LESS_THAN',s.ma('ABSOLUTE',s.ma('SUBTRACT',d,.016)),.0035),s.ma('GREATER_THAN',s.ma('FRACT',s.ma('MULTIPLY',V,75)),.4)); sh(dk,s.ma('MULTIPLY',ln,.55)); sh((.75,.55,.25,1) if b=='trou' else (.45,.47,.55,1),s.ma('MULTIPLY',ti,.7)); H((ln,-.6,.01))
    elif k in('hair','beard'):
        v=st(95,26,70) if k=='hair' else st(95,95,20); n=s.noise(1,3,v,.5); n2=s.noise(1,2,st(260,70,190) if k=='hair' else st(260,260,50))
        if D1: H((n,.9,.012))
        if 3 in RUNG: H((s.ma('MULTIPLY',n2,near),.7,.005))
        if P: sh((.30,.17,.10,1),mul((s.ss(n,.52,.78),.34))); sh((0,0,0,1),mul((s.ss(n,.50,.28),.55))); s.rv=n2; s.floor=.50
    elif k=='rib':
        a=s.ma('SINE',s.ma('MULTIPLY',U,2*math.pi/.034)); c=s.ma('ABSOLUTE',s.ma('SUBTRACT',s.ma('FRACT',s.ma('ADD',s.ma('MULTIPLY',V,42),s.ma('MULTIPLY',a,.22))),.5))
        if D1: H((a,.7,.012)); H((c,.8,.012))
        if 3 in RUNG: H((s.noise(260,4),.6,.004))
        if P: sh(dk,mul((s.ss(a,-.2,-1),.45))); sh(dk,mul((s.ss(c,.12,0),.30))); s.rv=s.noise(60,4); s.floor=.85
    elif k=='terry':
        n=s.vor(130,'SMOOTH_F1').outputs[0]
        if D1: H((s.noise(8,4),.5,.03)); H((n,.9,.010))
        if P: sh(dk,mul((s.ss(n,.35,.75),.35))); s.floor=.9
    elif k in('land','snow'):
        pl=m.name.split('|')[0]; q=dict(space=5.5,street=1.6,section=1.0).get(pl,1.25); far=s.noise(.16*q,8); n=s.noise(1.5*q,14,None,.5); cr=s.vor(2.3*q,'DISTANCE_TO_EDGE',s.warp(o,1.3*q,.35/q)).outputs[0]; sc_=s.n('ShaderNodeSeparateColor'); sc_.mode='HSV'; s.l(s.col,sc_.inputs[0]); gs=s.ss(sc_.outputs[1],.22,.42); bare=s.ma('SUBTRACT',1,gs); snow=s.ma('MULTIPLY',s.ss(lum,.50,.78),bare) if k=='land' else 1.0; rk=s.ma('MULTIPLY',s.ma('SUBTRACT',1,snow),bare); brk=s.ma('MULTIPLY',rk,s.ss(s.noise(.7*q,5),.50,.62))
        if D1: H((n,.75,.16/q)); H((s.ma('MULTIPLY',s.ss(cr,.07,0),brk),-.6,.05/q)); H((s.noise(17*q,8),.50,.016/q))
        if 2 in RUNG: z=s.xyz(o)[2]; stt=s.ma('SINE',s.ma('ADD',s.ma('MULTIPLY',z,9*q),s.ma('MULTIPLY',s.noise(.9*q,5),9))); H((s.ma('MULTIPLY',stt,rk),.35,.05/q)); wv=s.ma('SINE',s.ma('ADD',s.ma('MULTIPLY',s.xyz(o)[0],21*q),s.ma('MULTIPLY',s.noise(1.1*q,4),15))); H((s.ma('MULTIPLY',wv,snow),.16,.018/q))
        if 3 in RUNG: H((s.noise(95*q,3),.55,.004/q)); H((s.ma('MULTIPLY',s.noise(34*q,8,None,1),gs),1,.05/q))
        if P:
            sh(dk,s.ma('MULTIPLY',rk,s.ma('MULTIPLY',s.ss(n,.56,.34),.55))); sh((.62,.50,.38,1),s.ma('MULTIPLY',rk,s.ma('MULTIPLY',s.ss(far,.48,.66),.34))); sh(dk,s.ma('MULTIPLY',brk,s.ma('MULTIPLY',s.ss(cr,.03,0),.45))); sh((.42,.58,.80,1),s.ma('MULTIPLY',snow,s.ma('MULTIPLY',s.ss(n,.56,.36),.38))); sh((.80,.76,.72,1),s.ma('MULTIPLY',snow,s.ma('MULTIPLY',s.ss(far,.52,.70),.25))); cl=s.noise(5.5*q,10,None,.8); sh((.10,.17,.05,1),s.ma('MULTIPLY',gs,s.ma('MULTIPLY',s.ss(cl,.56,.36),.62))); sh((.66,.62,.26,1),s.ma('MULTIPLY',gs,s.ma('MULTIPLY',s.ss(far,.50,.68),.45))); sh((.36,.25,.15,1),s.ma('MULTIPLY',gs,s.ma('MULTIPLY',s.ss(n,.60,.72),.55))); s.rv=s.noise(60*q,4); s.floor=.66
    elif k=='cloud':
        n=s.noise(1.1,10,None,.4)
        if D1: H((n,1,.55)); H((s.noise(3.4,9,None,.7),1,.30)); H((s.noise(13,8),.7,.06))
        if P: sh((.62,.70,.82,1),mul((s.ss(n,.56,.38),.35))); s.floor=.95
    elif k in('wood','bark'):
        v=s.warp(st(9,9,1.1) if k=='wood' else st(16,16,2.5),1.0,.45); g=s.ma('FRACT',s.ma('MULTIPLY',s.noise(1,3,v),7)); n=s.noise(1,6,st(110,110,7))
        if D1: H((g,.35 if k=='wood' else .9,.010 if k=='wood' else .05)); H((n,.45,.004))
        if P: sh((.09,.04,.02,1),mul((s.ss(g,.40,1),.42))); sh((.09,.04,.02,1),mul((s.ss(n,.52,.75),.35))); s.rv=n; s.floor=.48
    elif k=='leaf':
        v=s.vor(11,'F1',s.warp(o,7,.05)); q=s.xyz(v.outputs['Color'])
        if D1: H((v.outputs[0],-1,.10)); H((s.noise(40,5),.5,.02))
        if P: sh((.10,.20,.04,1),s.ma('MULTIPLY',q[0],.55)); sh((.62,.62,.18,1),mul((s.ss(q[1],.62,1),.45))); s.floor=.7
    elif k in('plaster','brick','slab'):
        c=s.n('ShaderNodeCombineXYZ'); s.l(s.ma('ADD',s.xyz(o)[0],s.xyz(o)[1]) if k!='slab' else s.xyz(o)[0],c.inputs[0]); s.l(s.xyz(o)[2] if k!='slab' else s.xyz(o)[1],c.inputs[1]); n=s.noise(7,9); drip=s.noise(1,5,st(3.2,3.2,.35))
        if D1: H((n,.5,.03)); H((s.noise(55,5),.4,.006))
        if k!='plaster' and 2 in RUNG:
            t=s.n('ShaderNodeTexBrick',Scale=1.0); s.l(c.outputs[0],t.inputs['Vector']); [setattr(t.inputs[a],'default_value',x) for a,x in (('Brick Width',.42 if k=='brick' else 1.1),('Row Height',.15 if k=='brick' else .8),('Mortar Size',.012),('Mortar Smooth',.3))]; t.inputs['Color1'].default_value=(.72,.72,.72,1); t.inputs['Color2'].default_value=(1,1,1,1); t.inputs['Mortar'].default_value=(.35,.33,.30,1); s.col=s.mix(s.col,t.outputs[0],.85,'MULTIPLY'); H((t.outputs[1],-.8,.025))
        if P: sh(dk,mul((s.ss(drip,.52,.78),.38))); sh((.80,.74,.62,1),mul((s.ss(n,.56,.74),.35))); s.rv=n; s.floor=.78
    elif k=='brushed':
        n=s.noise(1,3,st(5,5,240)); 
        if D1: H((s.noise(6,4),.15,.01)); H((n,.25,.0015))
        if P: sh(dk,mul((s.ss(s.noise(9,8),.52,.76),.45))); s.rv=s.noise(5,7); s.floor=.34
    elif k=='leather':
        e=s.vor(75,'SMOOTH_F1').outputs[0]
        if D1: H((s.noise(13,4),.5,.010)); H((e,.55,.004))
        if P: sh((.30,.26,.24,1),mul((s.ss(s.noise(21,8),.56,.72),.30))); s.rv=s.noise(18,6); s.floor=.46
    elif k=='fire':
        n=s.noise(1.6,10,None,1.6)
        if D1: H((n,.8,.12))
        if P: sh((.90,.22,.03,1),mul((s.ss(n,.52,.70),.60))); sh((1,.95,.62,1),mul((s.ss(n,.46,.30),.60)))
    elif k=='pane':
        if P: sh(dk,mul((s.ss(s.noise(2.2,6),.40,.70),.55))); s.rv=s.noise(4,8); s.floor=.16
    else:
        n=s.noise(11,9)
        if D1: H((n,.35,.012)); H((s.noise(80,4),.3,.003))
        if P and b not in GLOSSY: sh(dk,mul((s.ss(n,.52,.76),.26))); s.rv=s.noise(15,7); s.floor=.42
    if 5 in RUNG and b not in GLOSSY and k!='fire' and not INKED:
        ao=s.n('ShaderNodeAmbientOcclusion',Distance=.16 if k not in('land','cloud','plaster') else .7); ao.samples=3; sh((.05,.03,.05,1),s.ma('MULTIPLY',s.ss(ao.outputs['AO'],.92,.28),.62))
_init=NT.__init__; _pbr=NT.pbr; _tone=NT.tone
def _i(s,m,pal,tint=0,mono=0): _init(s,m,pal,tint,mono); real(s) if RUNG else None
def micro(s,k=1,nr=None):
    s.own=1
    for h,a,d in s.hs: nr=s.bump(h,abs(a)*k,d*(1 if a>0 else -1),nr)
    s.own=0; return nr
def _p(s,col,rough=.5,nor=None,**k):
    if not RUNG or not hasattr(s,'hs'): return _pbr(s,col,rough,nor,**k)
    shiny=s.base in GLOSSY; rough=s.ma('MAXIMUM',rough,s.floor) if not hasattr(rough,'is_output') else s.ma('MAXIMUM',rough,s.floor)
    if 4 in RUNG and s.rv is not None: rough=s.ma('MINIMUM',s.ma('ADD',rough,s.ma('MULTIPLY',s.ma('SUBTRACT',s.rv,.5),.5)),1)
    if 4 in RUNG and not shiny:
        for a,mx in(('Coat_Weight',.16),('Metallic',.62)):
            if a in k: k[a]=s.ma('MULTIPLY',k[a],mx) if hasattr(k[a],'is_output') else k[a]*mx
        k['Coat_Roughness']=.42; k['Specular_IOR_Level']=min(.42,k.get('Specular_IOR_Level',.42))
    if s.base not in CLEAR: k.pop('Transmission_Weight',None)
    if nor is not None: nor=s.micnor(nor) if False else nor
    n=micro(s,1,nor); return _pbr(s,col,rough,n,**k)
def _t(s,nor=None): return _tone(s,nor if nor is not None else (micro(s,.75) if RUNG and getattr(s,'hs',None) else None))
_bump=NT.bump
def _b(s,h,st=.3,d=.02,nr=None): return _bump(s,h,st*(.22 if getattr(s,'kind','')=='skin' and RUNG and not getattr(s,'own',0) else 1),d,nr)          # a style may not wrinkle a face
NT.bump=_b; NT.__init__=_i; NT.pbr=_p; NT.tone=_t
def haze(objs,col,start,full,mx=.8):
    """rung 7: far things sink into the air"""
    if 7 not in RUNG: return
    for m in mats(objs):
        b=base_(m)
        if b in('sunb','sunh','skyd','photon','starw','flake','hot') or m.name.startswith('INK'): continue
        t=m.node_tree; out=next((n for n in t.nodes if n.type=='OUTPUT_MATERIAL'),None)
        if not out or not out.inputs[0].links: continue
        src=out.inputs[0].links[0].from_socket; cd=t.nodes.new('ShaderNodeCameraData'); mr=t.nodes.new('ShaderNodeMapRange'); mr.interpolation_type='SMOOTHSTEP'; mr.inputs[1].default_value=start; mr.inputs[2].default_value=full; mr.inputs[4].default_value=mx; e=t.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=col; x=t.nodes.new('ShaderNodeMixShader'); L=t.links.new; L(cd.outputs['View Distance'],mr.inputs[0]); L(mr.outputs[0],x.inputs[0]); L(src,x.inputs[1]); L(e.outputs[0],x.inputs[2]); L(x.outputs[0],out.inputs[0])
def strands(name):
    """rung 3: real hairs on top of the sculpted hair and beard, so the outline is soft and uneven; the beard hairs follow the jaw"""
    if 3 not in RUNG: return []
    import numpy as np
    out=[]; ch=CH[name]; rg=np.random.default_rng(len(name)*7)
    for o in list(ch['all']):
        if o.type!='MESH' or not len(o.data.materials) or o.data.materials[0] is None: continue
        b=base_(o.data.materials[0]); me=o.data
        if b not in('hair','beard') or len(me.polygons)<800: continue
        n=len(me.vertices); co=np.empty(n*3,'f'); me.vertices.foreach_get('co',co); co=co.reshape(-1,3); no=np.empty(n*3,'f'); me.vertices.foreach_get('normal',no); no=no.reshape(-1,3); sk=ch['tree']; ok_=np.array([(lambda h:h[0] is not None and (v-h[0]).dot(h[1])>.0035)(sk.find_nearest(v)) for v in map(Vector,co)]) if name!='' else None; cand=np.flatnonzero(ok_)
        if len(cand)<50: continue
        N=min(7000,len(cand)*2); ix=rg.choice(cand,N)
        fl=np.array((0,-.30,-1.0) if b=='beard' else (0,.55,.45),'f'); R_=rg.normal(0,1,(N,3)).astype('f'); d=no[ix]*(.55 if b=='beard' else .42)+fl*.85+R_*.20; d/=np.linalg.norm(d,axis=1)[:,None]; L_=(rg.uniform(.012,.030,N) if b=='beard' else rg.uniform(.007,.021,N))[:,None]; sd=np.cross(d,R_); sd/=np.linalg.norm(sd,axis=1)[:,None]+1e-6; w=.00115; p0=co[ix]-no[ix]*.002; p1=p0+d*L_*.55; p2=p1+(d*.8+fl*.35+R_*.08)*L_*.5
        V=np.stack([p0-sd*w,p0+sd*w,p1-sd*w*.8,p1+sd*w*.8,p2],1).reshape(-1,3); F=[]; 
        for i in range(N): q=i*5; F+=[(q,q+1,q+3,q+2),(q+2,q+3,q+4)]
        m2=bpy.data.meshes.new(o.name+'_s'); m2.from_pydata(V.tolist(),[],F); m2.polygons.foreach_set('use_smooth',[True]*len(F)); m2.materials.append(me.materials[0]); s_=bpy.data.objects.new(o.name+'_s',m2); S.collection.objects.link(s_); s_.parent=o.parent; s_.matrix_parent_inverse=o.matrix_parent_inverse.copy(); s_.location=o.location; s_.rotation_euler=o.rotation_euler; s_.scale=o.scale; s_['noink']=1; s_['nogeo']=1; s_['strand']=1
        if me.shape_keys and 'jaw' in me.shape_keys.key_blocks:
            kb=me.shape_keys.key_blocks['jaw']; jc=np.empty(n*3,'f'); kb.data.foreach_get('co',jc); dl=np.repeat(jc.reshape(-1,3)[ix]-co[ix],5,0); s_.shape_key_add(name='Basis'); k2=s_.shape_key_add(name='jaw'); k2.data.foreach_set('co',(V+dl).astype('f').ravel()); dr=k2.driver_add('value').driver; v=dr.variables.new(); v.name='j'; v.targets[0].id_type='KEY'; v.targets[0].id=me.shape_keys; v.targets[0].data_path='key_blocks["jaw"].value'; dr.expression='j'
        ch['all'].append(s_); out.append(s_)
    return out
def rockmesh(n,seed,m,r=1,flat=.7):
    random.seed(seed); bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=3,radius=r)
    for v in bm.verts:
        c=v.co.normalized(); q=c*1.3+Vector((seed*3.1,0,0)); v.co=c*r*(.72+.45*noise.noise(q)+.20*noise.noise(q*2.7)+.08*noise.noise(q*7)); v.co.z*=flat
        for a in(Vector((1,.4,.3)),Vector((-.3,1,.5)),Vector((.1,-.6,1))): a=a.normalized(); d=v.co.dot(a)-r*.62; v.co-=a*max(0,d)*.85
    me=bpy.data.meshes.new(n); bm.to_mesh(me); bm.free(); me.materials.append(M[m]); [setattr(p,'use_smooth',True) for p in me.polygons]; return me
def tuft(n,seed,m):
    random.seed(seed); vs=[];fs=[]
    for i in range(16):
        a=random.uniform(0,6.28); r=random.uniform(0,.10); x,y=cos(a)*r,sin(a)*r; h=random.uniform(.10,.24); b=random.uniform(.02,.11); w=.008; c=random.uniform(0,6.28); q=len(vs); dx,dy=cos(c)*w,sin(c)*w
        vs+=[(x-dx,y-dy,0),(x+dx,y+dy,0),(x-dx*.7+cos(a)*b*.4,y-dy*.7+sin(a)*b*.4,h*.6),(x+dx*.7+cos(a)*b*.4,y+dy*.7+sin(a)*b*.4,h*.6),(x+cos(a)*b,y+sin(a)*b,h)]; fs+=[(q,q+1,q+3,q+2),(q+2,q+3,q+4)]
    me=bpy.data.meshes.new(n); me.from_pydata(vs,[],fs); me.materials.append(M[m]); return me
def scatter(ground,meshes,n,box_,size,keep=.0,up=.6,seed=1,sink=.25,near=None):
    """rung 3: many small things, each one different, standing on the ground (one saved shape, many copies)"""
    if 3 not in RUNG: return []
    random.seed(seed); dg=bpy.context.evaluated_depsgraph_get(); out=[]; mw=ground.matrix_world; inv=mw.inverted(); t=0
    while len(out)<n and t<n*6:
        t+=1; x=random.uniform(box_[0],box_[1]); y=random.uniform(box_[2],box_[3])
        if keep and x*x+y*y<keep*keep: continue
        ok,p,nr,_=ground.ray_cast(inv@Vector((x,y,60)),(inv.to_3x3()@Vector((0,0,-1))).normalized())
        if not ok: continue
        p=mw@p; nr=(mw.to_3x3()@nr).normalized()
        if nr.z<up: continue
        z=size[0]*(size[1]/size[0])**(random.random()**2.2); o=bpy.data.objects.new('sc',random.choice(meshes)); S.collection.objects.link(o); o.location=p-nr*z*sink; o.rotation_euler=(random.uniform(-.25,.25),random.uniform(-.25,.25),random.uniform(0,6.28)); o.scale=(z*random.uniform(.8,1.25),z*random.uniform(.8,1.25),z); o['nogeo']=1; o['noink']=1; out.append(o)
    return out
def dress(place,k):
    """rungs 3 and 9 for each place"""
    if place=='summit' and 3 in RUNG:
        bpy.context.view_layer.update(); g=W['peak']; rk=[rockmesh(f'rk{i}',i+1,'rock') for i in range(4)]; sn=[rockmesh(f'sn{i}',i+9,'snow',1,.55) for i in range(4)]
        scatter(g,rk,110,(-12,12,-16,6),(.10,.75),2.1,.30,3,.30); scatter(g,rk,70,(-3.2,3.2,-3.4,2.6),(.02,.085),1.15,.5,4,.3); scatter(g,sn,420,(-4,4,-4.5,3),(.012,.065),.0,.5,5,.35); scatter(g,sn,90,(-10,10,-12,5),(.15,.6),2.0,.4,6,.5)
    if place=='street' and 3 in RUNG:
        rk=[rockmesh(f'pb{i}',i+1,'rock') for i in range(3)]; lf=[tuft(f'wd{i}',i,'leaf') for i in range(3)]; random.seed(3)
        for i in range(260):
            s_=random.choice((-1,1)); x=s_*random.uniform(2.05,2.24) if random.random()<.55 else random.uniform(-2.2,2.2); o=bpy.data.objects.new('sc',random.choice(rk)); S.collection.objects.link(o); z=random.uniform(.008,.028); o.location=(x,random.uniform(-3,12),z*.2); o.rotation_euler=(0,0,random.uniform(0,6)); o.scale=(z,)*3; o['nogeo']=o['noink']=1
        for i in range(70): s_=random.choice((-1,1)); o=bpy.data.objects.new('sc',random.choice(lf)); S.collection.objects.link(o); o.location=(s_*random.uniform(2.2,2.3),random.uniform(-3,14),.0); o.scale=(random.uniform(.6,1.2),)*3; o['nogeo']=o['noink']=1
    if place=='section' and 3 in RUNG:
        bpy.context.view_layer.update(); g=W['mt']; gr=[tuft(f'gr{i}',i,'leaf') for i in range(5)]; rk=[rockmesh(f'rk{i}',i+1,'rock') for i in range(4)]
        scatter(g,gr,1500,(-4,5,-3.2,4),(.55,1.35),0,.6,3,.0); scatter(g,rk,120,(-5,7,-3,6),(.03,.22),0,.5,5,.3); scatter(g,rk,120,(-4,10,4,12),(.10,.55),0,.1,6,.3)
    if place=='space' and 3 in RUNG and W['earth'].scale[0]>5:
        bpy.context.view_layer.update(); gr=[tuft(f'gr{i}',i,'leaf') for i in range(5)]; rk=[rockmesh(f'rk{i}',i+1,'rock') for i in range(4)]; scatter(W['globe'],gr,900,(-2.6,2.6,-2.2,1.4),(.32,.75),0,.5,3,.0); scatter(W['globe'],rk,110,(-2.6,2.6,-2.2,1.6),(.02,.10),0,.5,4,.3)
def motes(k,c,box_,n=40,col='flake'):
    """rung 9: dust that catches the light"""
    if 9 not in RUNG: return
    random.seed(k+50); me=None
    for i in range(n):
        o=ball(f'mt{i}',1,GONE,col,seg=6) if me is None else _link(bpy.data.objects.new(f'mt{i}',me)); me=o.data; o['noink']=1; o['nogeo']=1; p=Vector([random.uniform(-q,q) for q in box_]); ph=random.uniform(0,9); z=random.uniform(.0025,.0065)
        show(o,k,lambda f,p=p,ph=ph,z=z:(Vector(c)+p+Vector((.10*sin(f*.02+ph),.06*cos(f*.017+ph),.08*sin(f*.023+ph*2))),None,z))
