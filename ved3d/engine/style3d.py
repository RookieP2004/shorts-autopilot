"""Style engine: re-dress any saved asset in a 3D version of an art style.
A style = medium (how the surface is made) + light + palette + camera + motion + film finish. One shot mixes two or more:
one on the cast, another on the world, and often a third for the light or the finish.  restyle(objs, medium, ...) rebuilds materials only,
so the saved models never change."""
import colorsys, math
def _rgb(h): return lin(h)[:3]
def _hx(c): return '#%02X%02X%02X'%tuple(int(round(255*max(0,min(1,(x*12.92) if x<=.0031308 else 1.055*x**(1/2.4)-.055)))) for x in c[:3])
PAL={ # palette: (shadow ink, paper/light, accent, saturation, warm shift)
 'Orange':('#4A1E1A','#FFE9CC','#F2792B',1.05,.03),'Blue':('#14234A','#E6F0FA','#2F7FD0',1.0,-.03),'Red':('#3A0F18','#FBE6DC','#D8332F',1.08,.02),'Teal':('#0E3438','#E4F2EA','#1F9C93',1.0,-.01),'Gold':('#3B2710','#FFF1CF','#E2A62B',1.02,.03),'Neutral':('#262320','#F2EDE2','#8C857A',.62,0),'Green':('#15301C','#EEF4DC','#4E9A4A',1.0,0),'Pink':('#43162F','#FFEAF0','#EE6C9B',1.05,.01),'Violet':('#2A1747','#F0E8FA','#8A5BD0',1.05,-.01)}
class NT:
    def __init__(s,m,pal,tint=0,mono=0):
        s.m=m; s.pal=pal; m.use_nodes=True; s.t=m.node_tree; s.t.nodes.clear(); s.out=s.n('ShaderNodeOutputMaterial'); ink,pap,acc,sat,warm=PAL[pal]; s.ink,s.pap,s.acc=[(*_rgb(x),1) for x in (ink,pap,acc)]
        h=s.n('ShaderNodeHueSaturation',Saturation=sat*(1-mono)); h.inputs['Color'].default_value=lin(m.get('hx','#999999'))
        if m.get('attr'): a=s.n('ShaderNodeAttribute'); a.attribute_name=m['attr']; s.l(a.outputs['Color'],h.inputs['Color'])
        s.col=h.outputs[0]
        if tint: s.col=s.mix(s.col,s.acc,tint)
        s.tc=s.n('ShaderNodeTexCoord'); s.obj=s.tc.outputs['Object']; s.win=s.tc.outputs['Window']; g=s.n('ShaderNodeNewGeometry'); s.pos=g.outputs['Position']
    def n(s,t,**k):
        x=s.t.nodes.new(t)
        for a,v in k.items():
            i=x.inputs[a.replace('_',' ')]
            if hasattr(v,'is_output'): s.l(v,i)
            else: i.default_value=v
        return x
    def l(s,a,b): s.t.links.new(a,b)
    def mix(s,a,b,f,mode='MIX'):
        x=s.n('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type=mode; x.clamp_factor=True
        for v,i in ((f,0),(a,6),(b,7)):
            if hasattr(v,'is_output'): s.l(v,x.inputs[i])
            else: x.inputs[i].default_value=v
        return x.outputs[2]
    def ma(s,op,a,b=0,c=0):
        x=s.n('ShaderNodeMath'); x.operation=op
        for v,i in ((a,0),(b,1),(c,2)):
            if hasattr(v,'is_output'): s.l(v,x.inputs[i])
            elif i<len(x.inputs): x.inputs[i].default_value=v
        return x.outputs[0]
    def ss(s,a,lo,hi): x=s.n('ShaderNodeMapRange'); x.interpolation_type='SMOOTHSTEP'; s.l(a,x.inputs[0]); x.inputs[1].default_value=lo; x.inputs[2].default_value=hi; return x.outputs[0]
    def noise(s,sc,det=4,vec=None,dis=0): x=s.n('ShaderNodeTexNoise',Scale=sc,Detail=det,Distortion=dis); s.l(vec or s.obj,x.inputs['Vector']); return x.outputs[0]
    def noisec(s,sc,det=2,vec=None): x=s.n('ShaderNodeTexNoise',Scale=sc,Detail=det); s.l(vec or s.obj,x.inputs['Vector']); return x.outputs[1]
    def vor(s,sc,feat='F1',vec=None): x=s.n('ShaderNodeTexVoronoi'); x.feature=feat; x.inputs['Scale'].default_value=sc; s.l(vec or s.obj,x.inputs['Vector']); return x
    def xyz(s,v): x=s.n('ShaderNodeSeparateXYZ'); s.l(v,x.inputs[0]); return x.outputs
    def warp(s,v,sc,amt): 
        c=s.n('ShaderNodeVectorMath'); c.operation='SUBTRACT'; s.l(s.noisec(sc,2,v),c.inputs[0]); c.inputs[1].default_value=(.5,.5,.5); k=s.n('ShaderNodeVectorMath'); k.operation='SCALE'; s.l(c.outputs[0],k.inputs[0]); k.inputs['Scale'].default_value=amt
        a=s.n('ShaderNodeVectorMath'); a.operation='ADD'; s.l(v,a.inputs[0]); s.l(k.outputs[0],a.inputs[1]); return a.outputs[0]
    def bump(s,h,st=.3,d=.02,nr=None): x=s.n('ShaderNodeBump',Strength=st,Distance=d); s.l(h,x.inputs['Height']); (s.l(nr,x.inputs['Normal']) if nr else None); return x.outputs[0]
    def pbr(s,col,rough=.5,nor=None,**k):
        b=s.n('ShaderNodeBsdfPrincipled'); (s.l(col,b.inputs['Base Color']) if hasattr(col,'is_output') else setattr(b.inputs['Base Color'],'default_value',col)); (s.l(rough,b.inputs['Roughness']) if hasattr(rough,'is_output') else setattr(b.inputs['Roughness'],'default_value',rough))
        if nor: s.l(nor,b.inputs['Normal'])
        for a,v in k.items(): i=b.inputs[a.replace('_',' ')]; (s.l(v,i) if hasattr(v,'is_output') else setattr(i,'default_value',v))
        s.l(b.outputs[0],s.out.inputs[0]); return b
    def emi(s,col,st=1):
        e=s.n('ShaderNodeEmission',Strength=st); (s.l(col,e.inputs[0]) if hasattr(col,'is_output') else setattr(e.inputs[0],'default_value',col)); s.l(e.outputs[0],s.out.inputs[0]); return e
    def vm(s,op,a,b,sc=None):
        x=s.n('ShaderNodeVectorMath'); x.operation=op; s.l(a,x.inputs[0])
        if sc is not None: x.inputs['Scale'].default_value=sc
        elif hasattr(b,'is_output'): s.l(b,x.inputs[1])
        else: x.inputs[1].default_value=b
        return x
    def tone(s,nor=None):
        """light as a 0..1 value, with a real cast shadow (one ray to the sun): the base of every drawn style. Works on the GPU in Cycles"""
        g=s.n('ShaderNodeNewGeometry'); N_=nor or g.outputs['Normal']; lam=s.ma('MAXIMUM',s.vm('DOT_PRODUCT',N_,SUN).outputs['Value'],0); p=s.vm('ADD',g.outputs['Position'],s.vm('SCALE',g.outputs['Normal'],None,.03).outputs[0]).outputs[0]; p=s.vm('ADD',p,tuple(x*.06 for x in SUN)).outputs[0]
        r=s.n('ShaderNodeRaycast'); s.l(p,r.inputs['Position']); r.inputs['Direction'].default_value=SUN; r.inputs['Length'].default_value=30; sh=s.ma('SUBTRACT',1,s.ma('MULTIPLY',r.outputs['Is Hit'],.92)); z=s.xyz(N_)[2]
        return s.ma('POWER',s.ma('MINIMUM',s.ma('ADD',s.ma('MULTIPLY',s.ma('MULTIPLY',lam,sh),.98),s.ma('ADD',.08,s.ma('MULTIPLY',z,.05))),1),.55)
    def facet(s,q=.42):
        "flat folded planes on any shape: the surface direction jumps in steps instead of turning smoothly"
        g=s.n('ShaderNodeNewGeometry'); v=s.vm('SNAP',g.outputs['Normal'],(q,q,q)).outputs[0]; return s.vm('NORMALIZE',v,(0,0,0)).outputs[0]
    def facing(s,b=.5): x=s.n('ShaderNodeLayerWeight',Blend=b); return x.outputs['Facing']
    def lift(s,k):
        "towards the paper colour, but dark things (hair, beard, trousers) stay dark"
        b=s.n('ShaderNodeRGBToBW'); s.l(s.col,b.inputs[0]); return s.mix(s.col,s.pap,s.ma('MULTIPLY',s.ss(b.outputs[0],.03,.45),k))
    def pale(s,k):
        "a pattern painted only on light things, never on hair, skin or trousers"
        b=s.n('ShaderNodeRGBToBW'); s.l(s.col,b.inputs[0]); return 0 if getattr(s,'kind','') in('skin','hair','beard','denim') else s.ma('MULTIPLY',s.ss(b.outputs[0],.30,.60),k)
    def dark(s,c,k): return s.mix(c,s.ink,k)
SUN=(-.4,-.6,.7)
def _glow(s): return s.m.get('emit',0)
# ------------------------------------------------ the mediums. each: (engine, outline, hero-safe, builder)
MED={}
def medium(name,eng='C',line=0,hero=True,post=None,geo=None):
    def w(f): MED[name]=dict(eng=eng,line=line,hero=hero,post=post,geo=geo,f=f); return f
    return w
@medium('clay')
def _(s,k): n=s.noise(9*k); s.pbr(s.mix(s.col,s.ink,s.ma('MULTIPLY',s.ss(n,.45,.75),.16)),.62,s.bump(s.noise(34*k,5,None,.6),.42,.02,s.bump(s.noise(6*k,2),.5,.03)),Subsurface_Weight=.12,Subsurface_Scale=.05)
@medium('felt')
def _(s,k): n=s.noise(60*k,8); f=s.facing(.35); s.pbr(s.mix(s.mix(s.col,s.ink,s.ma('MULTIPLY',s.ss(n,.5,.72),.35)),s.pap,s.ma('MULTIPLY',f,.12)),1,s.bump(s.noise(120*k,8,None,1.5),1.0,.02),Sheen_Weight=.35,Sheen_Roughness=.5)
@medium('knit')
def _(s,k):
    x,y,z=s.xyz(s.obj); f=52*k; u=s.ma('MULTIPLY',s.ma('ADD',x,s.ma('MULTIPLY',y,.6)),f); tri=s.ma('ABSOLUTE',s.ma('SUBTRACT',s.ma('FRACT',u),.5)); v=s.ma('FRACT',s.ma('ADD',s.ma('MULTIPLY',z,f*.8),tri)); h=s.ma('MULTIPLY',s.ma('SINE',s.ma('MULTIPLY',v,pi)),s.ss(tri,.02,.22)); s.pbr(s.mix(s.dark(s.col,.55),s.col,s.ss(h,.05,.6)),1,s.bump(h,.8,.03,s.bump(s.noise(200*k,3),.4,.01)),Sheen_Weight=.8,Sheen_Roughness=.5)
@medium('embroidery')
def _(s,k):
    v=s.warp(s.obj,3*k,.10); x,y,z=s.xyz(v); w=s.ma('SINE',s.ma('MULTIPLY',s.ma('ADD',s.ma('ADD',x,z),s.ma('MULTIPLY',y,.5)),420*k)); c=s.vor(9*k).outputs['Color']; s.pbr(s.mix(s.mix(s.dark(s.col,.35),s.col,s.ss(w,-.8,.5)),c,.06),.42,s.bump(w,.9,.012),Sheen_Weight=.5,Anisotropic=.6)
@medium('velvet')
def _(s,k): f=s.facing(.5); n=s.noise(5*k,3); s.pbr(s.mix(s.dark(s.col,.55),s.lift(.35),s.ma('ADD',f,s.ma('MULTIPLY',n,.15))),.9,s.bump(s.noise(160*k,2),.15,.005),Sheen_Weight=1,Sheen_Roughness=.3)
@medium('paper')
def _(s,k): fib=s.noise(90*k,8,None,2.5); s.pbr(s.mix(s.lift(.10),s.ink,s.ma('MULTIPLY',s.ss(fib,.55,.8),.14)),1,s.bump(fib,.35,.008,s.bump(s.noise(3*k,2),.35,.05)))
@medium('origami',geo='facet')
def _(s,k): fib=s.noise(110*k,6,None,2); n=s.facet(.46); d=s.ma('ABSOLUTE',s.vm('DOT_PRODUCT',n,SUN).outputs['Value']); s.pbr(s.mix(s.dark(s.lift(.12),.30),s.lift(.16),s.ss(d,.05,.75)),1,s.bump(fib,.16,.006,n))
@medium('cardboard')
def _(s,k): x,y,z=s.xyz(s.obj); w=s.ma('SINE',s.ma('MULTIPLY',s.ma('ADD',x,y),150*k)); s.pbr(s.mix(s.mix(s.col,(.46,.27,.13,1),.42),s.ink,s.ma('MULTIPLY',s.ss(s.noise(40*k,8,None,2),.5,.8),.25)),1,s.bump(w,.28,.01))
@medium('wood')
def _(s,k): v=s.warp(s.obj,2.2*k,.16); x,y,z=s.xyz(v); r_=s.ma('FRACT',s.ma('MULTIPLY',s.ma('ADD',s.ma('ADD',x,s.ma('MULTIPLY',y,.7)),s.ma('MULTIPLY',z,.12)),17*k)); ch=s.vor(16*k,'SMOOTH_F1').outputs[0]; s.pbr(s.mix(s.mix(s.col,(.42,.22,.09,1),.34),s.ink,s.ma('MULTIPLY',s.ss(r_,.35,1),.42)),.48,s.bump(ch,.55,.03,s.bump(r_,.2,.006)),Coat_Weight=.15)
@medium('porcelain')
def _(s,k): n=s.ss(s.noise(7*k,3,None,2.2),.60,.64); s.pbr(s.mix(s.lift(.30),(.10,.24,.55,1),s.ma('MULTIPLY',n,s.pale(.42))),.10,None,Coat_Weight=1,Subsurface_Weight=.2,Subsurface_Scale=.04)
@medium('crackle')
def _(s,k): e=s.vor(13*k,'DISTANCE_TO_EDGE').outputs[0]; s.pbr(s.mix((.05,.03,.02,1),s.lift(.12),s.ss(e,.006,.022)),.16,s.bump(s.ss(e,0,.03),.3,.01),Coat_Weight=1)
@medium('marble',hero=False)
def _(s,k): v=s.ss(s.noise(3.2*k,9,None,3.4),.46,.54); w=s.ma('MULTIPLY',v,s.ma('SUBTRACT',1,v)); s.pbr(s.mix(s.lift(.45),s.ink,s.ma('MULTIPLY',w,2.6)),.14,None,Coat_Weight=.6)
@medium('brass',hero=False)
def _(s,k): n=s.noise(24*k,7); s.pbr(s.mix(s.mix(s.col,(.80,.52,.18,1),.55),s.ink,s.ma('MULTIPLY',s.ss(n,.55,.8),.5)),s.ma('ADD',.16,s.ma('MULTIPLY',n,.28)),s.bump(s.noise(9*k,3),.12,.02),Metallic=1)
@medium('tintoy')
def _(s,k): n=s.ss(s.noise(16*k,8,None,1),.66,.72); s.pbr(s.mix(s.col,(.16,.07,.03,1),s.ma('MULTIPLY',n,.7)),s.ma('ADD',.16,s.ma('MULTIPLY',n,.6)),s.bump(s.noise(5*k,2),.15,.02),Metallic=.45,Coat_Weight=.8)
@medium('enamel')
def _(s,k): f=s.facing(.22); s.pbr(s.mix(s.col,(.85,.60,.22,1),s.ss(f,.62,.72)),.12,None,Metallic=s.ss(f,.62,.72),Coat_Weight=1)
@medium('glass',hero=False)
def _(s,k): s.pbr(s.lift(.35),.06,s.bump(s.noise(4*k,2),.25,.05),Transmission_Weight=.82,IOR=1.42,Coat_Weight=.6)
@medium('ice',hero=False)
def _(s,k): n=s.noise(6*k,8,None,1.2); s.pbr(s.mix(s.mix(s.col,(.62,.82,.95,1),.55),(1,1,1,1),s.ss(n,.5,.75)),s.ma('ADD',.08,s.ma('MULTIPLY',n,.5)),s.bump(n,.7,.05),Transmission_Weight=.45,IOR=1.31,Subsurface_Weight=.5,Subsurface_Scale=.15)
@medium('candy')
def _(s,k): h=s.n('ShaderNodeHueSaturation',Saturation=1.1,Value=1.05); s.l(s.col,h.inputs['Color']); s.pbr(h.outputs[0],.14,s.bump(s.noise(3*k,2),.10,.04),Coat_Weight=1,Subsurface_Weight=.5,Subsurface_Scale=.08)
@medium('wax')
def _(s,k): s.pbr(s.lift(.14),.34,s.bump(s.noise(7*k,4,None,1),.4,.03),Subsurface_Weight=.85,Subsurface_Scale=.12)
@medium('latex')
def _(s,k): s.pbr(s.col,.05,None,Coat_Weight=1,Subsurface_Weight=.15,Subsurface_Scale=.05,Specular_IOR_Level=.8)
@medium('leather')
def _(s,k): e=s.vor(46*k,'SMOOTH_F1').outputs[0]; s.pbr(s.mix(s.col,s.ink,s.ma('MULTIPLY',s.ss(e,.3,.7),.35)),.42,s.bump(e,.55,.012))
@medium('sand',hero=False)
def _(s,k): n=s.noise(240*k,2); s.pbr(s.mix(s.mix(s.col,(.80,.60,.34,1),.45),s.ink,s.ma('MULTIPLY',s.ss(n,.52,.7),.45)),1,s.bump(n,.9,.012,s.bump(s.noise(6*k,4),.5,.05)))
@medium('mosaic')
def _(s,k): v=s.vor(21*k); e=s.vor(21*k,'DISTANCE_TO_EDGE').outputs[0]; g=s.ss(e,.035,.07); s.pbr(s.mix((.20,.17,.14,1),s.mix(s.col,v.outputs['Color'],.05),g),s.ma('SUBTRACT',.95,s.ma('MULTIPLY',g,.75)),s.bump(g,.7,.015),Coat_Weight=.3)
@medium('stainedglass','E')
def _(s,k): v=s.vor(6.5*k); e=s.vor(6.5*k,'DISTANCE_TO_EDGE').outputs[0]; g=s.ss(e,.03,.05); h=s.n('ShaderNodeHueSaturation',Saturation=1.35,Value=1.25); s.l(s.mix(s.col,v.outputs['Color'],.08),h.inputs['Color']); t=s.tone(); s.emi(s.mix((.008,.008,.012,1),s.mix(s.mix(h.outputs[0],s.ink,.35),h.outputs[0],t),g),1.15)
@medium('tapestry')
def _(s,k): x,y,z=s.xyz(s.obj); a=s.ma('SINE',s.ma('MULTIPLY',s.ma('ADD',x,y),300*k)); b=s.ma('SINE',s.ma('MULTIPLY',z,210*k)); h=s.ma('MULTIPLY',a,b); s.pbr(s.mix(s.dark(s.col,.45),s.lift(.08),s.ss(h,-.5,.4)),1,s.bump(h,.8,.012),Sheen_Weight=.4)
# ---- drawn in 3D (light turned into ink)
@medium('toon','E',line=.009)
def _(s,k): t=s.tone(); s.emi(s.mix(s.mix(s.col,s.ink,.52),s.mix(s.col,s.lift(.30),s.ss(t,.86,.88)),s.ss(t,.44,.47)),1)
@medium('ukiyo','E',line=.011)
def _(s,k): t=s.tone(); g=s.ma('SINE',s.ma('MULTIPLY',s.xyz(s.warp(s.obj,1.5*k,.35))[2],70*k)); base=s.lift(.20); c=s.mix(s.mix(base,s.ink,.42),base,s.ss(t,.50,.56)); c=s.mix(c,s.ink,s.ma('MULTIPLY',s.ss(g,.82,.95),.16)); s.emi(s.mix(c,s.pap,s.ma('MULTIPLY',s.ss(s.noise(70*k,6),.58,.70),.30)),1)
@medium('engraving','E',line=.006)
def _(s,k):
    t=s.tone(); x,y,z=s.xyz(s.warp(s.obj,2*k,.07)); a=s.ma('FRACT',s.ma('MULTIPLY',s.ma('ADD',z,s.ma('MULTIPLY',x,.55)),72*k)); b=s.ma('FRACT',s.ma('MULTIPLY',s.ma('SUBTRACT',z,s.ma('MULTIPLY',x,.8)),72*k)); d=s.ma('SUBTRACT',1,t); l1=s.ma('LESS_THAN',a,s.ma('MULTIPLY',d,1.05)); l2=s.ma('LESS_THAN',b,s.ma('MULTIPLY',s.ma('SUBTRACT',d,.40),1.1)); lum=s.n('ShaderNodeRGBToBW'); s.l(s.col,lum.inputs[0]); solid=s.ma('LESS_THAN',lum.outputs[0],.035); s.emi(s.mix(s.mix(s.pap,s.col,.30),s.ink,s.ma('MAXIMUM',s.ma('MAXIMUM',l1,l2),solid)),1)
@medium('comic','E',line=.012)
def _(s,k):
    t=s.tone(); x,y,z=s.xyz(s.win); f=120*k; u=s.ma('MULTIPLY',s.ma('ADD',s.ma('MULTIPLY',x,.5625),y),f*.7071); v=s.ma('MULTIPLY',s.ma('SUBTRACT',s.ma('MULTIPLY',x,.5625),y),f*.7071); fu=s.ma('SUBTRACT',s.ma('FRACT',u),.5); fv=s.ma('SUBTRACT',s.ma('FRACT',v),.5); d=s.ma('SQRT',s.ma('ADD',s.ma('MULTIPLY',fu,fu),s.ma('MULTIPLY',fv,fv))); dot=s.ma('LESS_THAN',d,s.ma('MULTIPLY',s.ma('SUBTRACT',.86,t),.95)); h=s.n('ShaderNodeHueSaturation',Saturation=1.05,Value=1.05); s.l(s.col,h.inputs['Color']); s.emi(s.mix(h.outputs[0],s.mix(h.outputs[0],s.ink,.62),dot),1)
@medium('riso','E',line=0)
def _(s,k):
    t=s.tone(); lum=s.n('ShaderNodeRGBToBW'); s.l(s.col,lum.inputs[0]); v=s.ma('MULTIPLY',s.ma('POWER',lum.outputs[0],.45),s.ma('ADD',.45,s.ma('MULTIPLY',t,.62))); g=s.ma('MULTIPLY',s.ma('SUBTRACT',s.noise(900,2,s.win),.5),.55); v=s.ma('ADD',v,g); s.emi(s.mix(s.ink,s.mix(s.mix(s.acc,s.col,.45),s.pap,s.ss(v,.66,.82)),s.ss(v,.20,.34)),1)
@medium('watercolor','E',line=.004)
def _(s,k): t=s.tone(); n=s.noise(5*k,6,None,1.2); g=s.noise(85*k,6); f=s.facing(.3); wet=s.mix(s.pap,s.col,s.ma('ADD',.50,s.ma('MULTIPLY',n,.55))); c=s.mix(s.mix(wet,s.ink,.34),wet,s.ss(t,.30,.80)); c=s.mix(c,s.mix(s.col,s.ink,.30),s.ma('MULTIPLY',s.ss(f,.70,.95),.65)); s.emi(s.mix(c,s.pap,s.ma('MULTIPLY',s.ss(g,.52,.72),.28)),1)
@medium('gouache','E',line=0)
def _(s,k): t=s.tone(s.bump(s.noise(7*k,3,None,1.5),.9,.06)); b=s.noise(26*k,5,None,2); c=s.mix(s.mix(s.col,s.ink,.40),s.lift(.16),s.ss(s.ma('ADD',t,s.ma('MULTIPLY',s.ma('SUBTRACT',b,.5),.34)),.46,.60)); s.emi(s.mix(c,s.mix(c,s.pap,.5),s.ma('MULTIPLY',s.ss(b,.60,.66),.22)),1)
@medium('oil')
def _(s,k):
    v=s.warp(s.obj,2.6*k,.30); mp=s.n('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1,1,.22); mp.inputs['Rotation'].default_value=(.5,.6,.3); s.l(v,mp.inputs[0]); c=s.vor(30*k,'F1',mp.outputs[0]); hs=s.n('ShaderNodeHueSaturation',Saturation=1.06); s.l(s.col,hs.inputs['Color']); q=s.xyz(c.outputs['Color']); s.l(s.ma('ADD',.478,s.ma('MULTIPLY',q[0],.045)),hs.inputs['Hue']); s.l(s.ma('ADD',.72,s.ma('MULTIPLY',q[1],.58)),hs.inputs['Value']); s.pbr(hs.outputs[0],.36,s.bump(s.ma('ADD',c.outputs[0],s.noise(60*k,3,mp.outputs[0])),.85,.03),Coat_Weight=.35)
@medium('pencil','E',line=.005)
def _(s,k): t=s.tone(); x,y,z=s.xyz(s.warp(s.obj,5*k,.05)); w=s.ma('FRACT',s.ma('MULTIPLY',s.ma('ADD',x,s.ma('ADD',z,s.ma('MULTIPLY',y,.4))),95*k)); g=s.noise(150*k,5); d=s.ma('SUBTRACT',1,t); m=s.ss(s.ma('SUBTRACT',s.ma('ADD',s.ma('MULTIPLY',d,1.15),s.ma('MULTIPLY',g,.55)),w),.05,.45); s.emi(s.mix(s.mix(s.pap,s.col,.50),s.mix(s.col,s.ink,.72),s.ma('MULTIPLY',m,.85)),1)
@medium('chalk','E',line=0)
def _(s,k): t=s.tone(); f=s.facing(.45); g=s.noise(70*k,7,None,1.5); e=s.ss(f,.58,.80); a=s.ma('MAXIMUM',e,s.ma('ADD',.18,s.ma('MULTIPLY',t,.62))); a=s.ma('MULTIPLY',a,s.ss(g,.25,.52)); s.emi(s.mix((.022,.050,.042,1),s.mix(s.col,(1,1,1,1),.42),a),1.05)
@medium('pastel','E',line=0)
def _(s,k): t=s.tone(); g=s.noise(48*k,8,None,1); c=s.mix(s.mix(s.col,s.ink,.45),s.lift(.32),s.ss(t,.18,.95)); s.emi(s.mix(c,s.pap,s.ma('MULTIPLY',s.ss(g,.50,.62),.42)),1)
def _blue(s,k):
    f=s.facing(.4); x,y,z=s.xyz(s.obj); g=s.ma('MAXIMUM',s.ma('MAXIMUM',*[s.ma('GREATER_THAN',s.ma('FRACT',s.ma('ADD',s.ma('MULTIPLY',q,9*k),50.0)),.94) for q in (x,z)]),0); t=s.tone(); lum=s.n('ShaderNodeRGBToBW'); s.l(s.col,lum.inputs[0]); body=s.mix((.010,.060,.20,1),(.05,.22,.52,1),s.ma('MULTIPLY',t,s.ma('ADD',.25,lum.outputs[0]))); s.emi(s.mix(body,(.85,.95,1,1),s.ma('MAXIMUM',s.ma('MULTIPLY',s.ss(f,.66,.80),s.ma('SUBTRACT',1,s.ss(s.xyz(s.n('ShaderNodeNewGeometry').outputs['Normal'])[2],.55,.85))),s.ma('MULTIPLY',g,.35))),1.1)
MED['blueprint']=dict(eng='E',line=0,hero=True,post=None,geo=None,f=_blue)
@medium('thermal','E',line=0)
def _(s,k):
    t=s.tone(); n=s.noise(3*k,3); v=s.ma('ADD',s.ma('MULTIPLY',t,.62),s.ma('MULTIPLY',n,.42)); hot=s.m.get('heat',.5); v=s.ma('ADD',v,(hot-.5)*1.1); r=s.n('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].color=lin('#12063A'); e[1].color=lin('#FFF6C8')
    for p,c in ((.22,'#4B1287'),(.42,'#C2206B'),(.62,'#F4692A'),(.82,'#FFC93A')): q=e.new(p); q.color=lin(c)
    s.l(v,r.inputs[0]); s.emi(r.outputs[0],1)
@medium('neon','E',line=0)
def _(s,k): f=s.facing(.5); t=s.tone(); h=s.n('ShaderNodeHueSaturation',Saturation=1.6,Value=1.5); s.l(s.mix(s.col,s.acc,.35),h.inputs['Color']); s.emi(s.mix(s.mix((.010,.008,.030,1),s.col,s.ma('MULTIPLY',t,.16)),h.outputs[0],s.ss(f,.55,.86)),2.0)
@medium('hologram','E',hero=False)
def _(s,k): f=s.facing(.5); w=s.ma('GREATER_THAN',s.ma('FRACT',s.ma('MULTIPLY',s.xyz(s.pos)[2],38*k)),.30); s.emi(s.mix((.004,.03,.05,1),s.mix(s.acc,(.4,1,1,1),.6),s.ma('MULTIPLY',s.ma('ADD',s.ss(f,.25,.9),.16),s.ma('ADD',.35,s.ma('MULTIPLY',w,.65)))),1.7)
@medium('xray','E',hero=False)
def _(s,k): f=s.facing(.35); s.emi(s.mix((.006,.016,.035,1),(.78,.92,1,1),s.ma('POWER',f,1.6)),1.3)
@medium('lowpoly','E',geo='facet')
def _(s,k): t=s.tone(s.facet(.34)); s.emi(s.mix(s.mix(s.col,s.ink,.50),s.lift(.10),s.ss(t,.05,.95)),1)
@medium('silhouette','E',hero=False)
def _(s,k): f=s.facing(.3); s.emi(s.mix(s.mix(s.ink,s.col,.10),s.acc,s.ss(f,.72,.95)),1)
@medium('goldleaf')
def _(s,k): n=s.ss(s.vor(11*k,'DISTANCE_TO_EDGE').outputs[0],.01,.03); g=s.ss(s.noise(4*k,5,None,1),.50,.56); mt=s.ma('MULTIPLY',g,n); s.pbr(s.mix(s.col,(.90,.62,.20,1),mt),s.ma('SUBTRACT',.60,s.ma('MULTIPLY',mt,.38)),s.bump(s.noise(38*k,5),.35,.01),Metallic=mt)
@medium('fresco')
def _(s,k): n=s.noise(12*k,8,None,1); e=s.vor(3.2*k,'DISTANCE_TO_EDGE',s.warp(s.obj,5*k,.12)).outputs[0]; s.pbr(s.mix(s.lift(.24),s.ink,s.ma('MAXIMUM',s.ma('MULTIPLY',s.ss(n,.55,.75),.20),s.ma('MULTIPLY',s.ma('LESS_THAN',e,.006),.55))),.95,s.bump(n,.45,.02))
@medium('lacquer')
def _(s,k): s.pbr(s.mix(s.col,(.30,.01,.01,1),.10),.04,None,Coat_Weight=1,Coat_Roughness=.02)
@medium('pixel','E',post='pixel')
def _(s,k): t=s.tone(); s.emi(s.mix(s.mix(s.col,s.ink,.45),s.lift(.18),s.ss(t,.4,.7)),1)
@medium('iridescent')
def _(s,k): f=s.facing(.5); h=s.n('ShaderNodeHueSaturation',Saturation=1.2); s.l(s.lift(.25),h.inputs['Color']); s.l(s.ma('ADD',.40,s.ma('MULTIPLY',f,.28)),h.inputs['Hue']); s.pbr(h.outputs[0],.18,s.bump(s.noise(4*k,2),.15,.04),Metallic=.55,Coat_Weight=1)
@medium('stone',hero=False)
def _(s,k): n=s.noise(8*k,9); s.pbr(s.mix(s.mix(s.col,(.42,.40,.37,1),.55),s.ink,s.ma('MULTIPLY',s.ss(n,.5,.75),.4)),.92,s.bump(n,.9,.06))
@medium('batik','E',line=.005)
def _(s,k): t=s.tone(); v=s.vor(8*k); d=s.ma('SINE',s.ma('MULTIPLY',v.outputs[0],46)); c=s.mix(s.mix(s.col,s.ink,.5),s.lift(.1),s.ss(t,.35,.6)); s.emi(s.mix(c,s.mix(s.pap,s.acc,.35),s.ma('MULTIPLY',s.ss(d,.80,.93),.5)),1)
@medium('voxel',hero=False,geo='voxel')
def _(s,k): s.pbr(s.mix(s.col,s.ink,s.ma('MULTIPLY',s.ss(s.noise(5*k,0),.45,.55),.10)),.7,None)
@medium('wire','E',hero=False,geo='wire')
def _(s,k): s.emi(s.mix(s.acc,s.pap,.45),1.5)
# ------------------------------------------------ apply
def mats(objs): return {sl.material for o in objs if o.data is not None and hasattr(o.data,'materials') for sl in o.material_slots if sl.material}
KEEP=('white','iris','black','glint','teeth','tongue','mouth')                    # eyes stay alive in every style
def restyle(objs,med,pal='Orange',scale=1.0,tint=0.0,mono=0.0,heat=None,keep=()):
    M_=MED[med]; done=set()
    for m in mats(objs):
        b=m.name.split('|')[-1].split('.')[0]
        if b.startswith('INK') or b in keep: continue
        if heat is not None: m['heat']=heat
        if b in KEEP and M_['hero']:
            if M_['eng']=='E': s=NT(m,pal); s.emi(s.col,1.0 if b!='glint' else 2)
            continue
        if m.get('emit',0)>=1:
            s=NT(m,pal)
            if b in('photon','starw','bulb','windowL','flake') or M_['eng']=='E': s.emi(s.col,m['emit']*(1 if M_['eng']=='C' else .5) if b!='sunb' else 1.6); continue
            M_['f'](NT(m,pal,tint,mono),scale); bs=next((x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED'),None)            # a glowing thing keeps its surface: stitched, folded, blown...
            if bs:
                i=bs.inputs['Base Color']; (m.node_tree.links.new(i.links[0].from_socket,bs.inputs['Emission Color']) if i.links else None); bs.inputs['Emission Strength'].default_value=min(1.6,m['emit']*.5); bs.inputs['Transmission Weight'].default_value=0
            continue
        M_['f'](NT(m,pal,tint,mono),scale)
    if M_['geo']=='facet':
        for o in objs:
            if o.type=='MESH' and len(o.data.polygons)>120 and not any(x in o.name for x in ('skin','beard','brow','lid','lash','ew','ir','pu','gl')):
                d=o.modifiers.new('fac','DECIMATE'); d.ratio=max(.012,min(.5,260/len(o.data.polygons)))
                for p in o.data.polygons: p.use_smooth=False
    if M_['geo'] in('voxel','wire'):
        for o in objs:
            if o.type!='MESH' or len(o.data.polygons)<7 or o.get('nogeo'): continue
            if M_['geo']=='voxel': d=o.modifiers.new('vox','REMESH'); d.mode='BLOCKS'; d.octree_depth=int(o.get('vox',5)); d.scale=.95; d.use_remove_disconnected=False
            else: d=o.modifiers.new('wir','WIREFRAME'); d.thickness=.012; d.use_even_offset=False
    return M_
def outline(objs,w,pal='Orange'):
    """ink line: a slightly bigger copy turned inside out"""
    if not w: return
    m=bpy.data.materials.get('INK_'+pal) or bpy.data.materials.new('INK_'+pal); s=NT(m,pal); e=s.emi(s.ink,1); gq=s.n('ShaderNodeNewGeometry'); tr_=s.n('ShaderNodeBsdfTransparent'); mx=s.n('ShaderNodeMixShader'); s.l(gq.outputs['Backfacing'],mx.inputs[0]); s.l(e.outputs[0],mx.inputs[1]); s.l(tr_.outputs[0],mx.inputs[2]); s.l(mx.outputs[0],s.out.inputs[0])
    for o in objs:
        if o.type not in('MESH','CURVE','FONT') or o.data is None or not len(o.data.materials) or o.data.shape_keys and False: continue
        if any(x in o.name for x in ('.gl','.ir','.pu','cav','ton','lash','lip','INKX')) or o.get('noink'): continue
        if m.name not in [x.name for x in o.data.materials if x]: o.data.materials.append(m)
        q=o.modifiers.new('ink','SOLIDIFY'); sc=max(.2,sum(abs(x) for x in o.matrix_world.to_scale())/3); q.thickness=-w/sc; q.offset=-1 if False else 1; q.use_flip_normals=True; q.use_rim=False; q.material_offset=len(o.data.materials)-1
LIGHT={ # key(col,energy,pos) fill rim world(strength,colour) exposure
 'Studio':((1,.90,.76),1,(-3,-4.4,4.2),.9,.9,(.32,(.55,.53,.52)),.05),'Daylight':((1,.95,.84),1.35,(-4,-3.2,6),1.0,.6,(.55,(.50,.66,.92)),.0),'Reflected':((.95,.94,1),.7,(-2,-5,3),1.9,.9,(.5,(.62,.60,.62)),.05),'Sunset':((1,.52,.22),1.5,(-6,-2.4,1.9),.7,1.6,(.34,(.62,.36,.48)),.0),
 'Transmitted':((1,.88,.70),.55,(-2,-5,4),.7,2.6,(.45,(.80,.66,.52)),.05),'Backlit':((1,.86,.66),.35,(-2,-5,3),.7,3.4,(.30,(.46,.52,.70)),.05),'Emissive':((.70,.62,1),.30,(-3,-4,4),.5,1.6,(.12,(.16,.12,.34)),.10),'Chiaroscuro':((1,.78,.50),1.7,(-4.6,-2.2,3.4),.10,.5,(.05,(.20,.16,.20)),.05),
 'Night':((.55,.70,1),.7,(-3,-3.4,5),.35,1.8,(.16,(.10,.16,.40)),.15),'Underwater':((.45,.95,.92),1.0,(0,-2.6,6),.9,.8,(.40,(.08,.42,.52)),.05),'False colour':((1,.40,.75),1.0,(-4,-3.4,3.6),1.4,1.6,(.30,(.20,.60,.70)),.05),'Firelight':((1,.48,.16),1.5,(-1.6,-3.4,1.1),.25,.8,(.10,(.24,.12,.16)),.10),'Overcast':((.90,.94,1),.55,(-1,-3,7),1.5,.5,(.85,(.74,.78,.84)),-.05)}
def skies(objs,med,pal,k):
    """the sky takes the style too: woodblock bands, engraved lines, dots, brush cells, weave, tiles..."""
    for m in mats(objs):
        s=NT(m,pal); b=s.col; x,y,z=s.xyz(s.win); u=s.ma('MULTIPLY',x,.5625); gr=s.noise(700,2,s.win); fam=med
        if med in('engraving','pencil'): w=s.ma('FRACT',s.ma('MULTIPLY',y,95*k)); b=s.mix(s.mix(s.pap,b,.45),s.ink,s.ma('MULTIPLY',s.ma('LESS_THAN',w,s.ma('MULTIPLY',y,.42)),.8))
        elif med=='ukiyo': q=s.ma('DIVIDE',s.ma('FLOOR',s.ma('MULTIPLY',y,7)),7); b=s.mix(s.mix(b,s.pap,.55),s.mix(b,s.ink,.35),s.ss(y,.80,1.02)); b=s.mix(b,s.pap,s.ma('MULTIPLY',gr,.18))
        elif med=='comic':
            f=46*k; a=s.ma('MULTIPLY',s.ma('ADD',u,y),f); c=s.ma('MULTIPLY',s.ma('SUBTRACT',u,y),f); p=s.ma('SUBTRACT',s.ma('FRACT',a),.5); q=s.ma('SUBTRACT',s.ma('FRACT',c),.5); d=s.ma('SQRT',s.ma('ADD',s.ma('MULTIPLY',p,p),s.ma('MULTIPLY',q,q))); b=s.mix(s.mix(b,s.pap,.55),b,s.ma('LESS_THAN',d,s.ma('MULTIPLY',y,.62)))
        elif med in('oil','watercolor','gouache','pastel','fresco','mosaic','stainedglass','crackle'):
            sc={'oil':34,'mosaic':30,'stainedglass':11,'crackle':16}.get(med,9)*k; cm=s.n('ShaderNodeCombineXYZ'); s.l(u,cm.inputs[0]); s.l(y,cm.inputs[1]); v=s.warp(cm.outputs[0],5,.05 if med not in('mosaic','stainedglass') else 0); vo=s.vor(sc,'F1',v); h=s.n('ShaderNodeHueSaturation'); s.l(b,h.inputs['Color']); qq=s.xyz(vo.outputs['Color']); s.l(s.ma('ADD',.86,s.ma('MULTIPLY',qq[0] if med in('oil','mosaic','stainedglass','crackle') else s.noise(sc*.6,6,v,1.5),.28)),h.inputs['Value']); b=h.outputs[0]
            if med in('mosaic','stainedglass','crackle'): b=s.mix(s.ink,b,s.ss(s.vor(sc,'DISTANCE_TO_EDGE',v).outputs[0],.02,.05))
            elif med!='oil': b=s.mix(b,s.pap,s.ma('MULTIPLY',s.ss(s.noise(120,6,s.win),.45,.75),.30))
        elif med in('knit','tapestry','embroidery','felt','velvet','batik','cardboard'):
            w=s.ma('MULTIPLY',s.ma('ADD',s.ma('SINE',s.ma('MULTIPLY',u,620*k)),s.ma('SINE',s.ma('MULTIPLY',y,620*k))),.5) if med!='felt' else s.noise(160,7,s.win,1.5); b=s.mix(s.mix(b,s.ink,.16),b,s.ss(w,-.5,.5) if med!='felt' else w)
        elif med in('paper','origami','riso'): b=s.mix(b,s.pap,s.ma('MULTIPLY',s.ss(s.noise(260,7,s.win,2),.45,.72),.30 if med!='riso' else .6)); b=s.mix(b,s.acc,.35) if med=='riso' else b
        elif med=='blueprint': g=s.ma('MAXIMUM',s.ma('GREATER_THAN',s.ma('FRACT',s.ma('MULTIPLY',u,22)),.965),s.ma('GREATER_THAN',s.ma('FRACT',s.ma('MULTIPLY',y,22)),.965)); b=s.mix((.012,.075,.24,1),(.30,.52,.85,1),s.ma('MULTIPLY',g,.55))
        elif med in('thermal','neon','hologram','xray','wire'): b=s.mix((.010,.008,.045,1) if med!='thermal' else (.05,.012,.16,1),b,.07)
        elif med=='chalk': b=s.mix((.022,.050,.042,1),s.pap,s.ma('MULTIPLY',s.ss(s.noise(40,8,s.win,1),.45,.9),.14))
        elif med=='silhouette': b=s.mix(b,s.acc,.55)
        s.emi(b,1.0)
