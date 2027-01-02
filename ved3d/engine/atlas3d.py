"""Turns every style on the Style Atlas into a 3D recipe, and picks styles for a film without repeating itself.
  python3 ved3d/engine/atlas3d.py build                     -> ved3d/atlas/styles3d.json (all styles)
  python3 ved3d/engine/atlas3d.py plan films/<id>/needs.json  -> films/<id>/plan.json (2-3 styles per shot; adds to atlas/used.json)
  python3 ved3d/engine/atlas3d.py find "<words>"
recipe = medium (surface) + texture scale + palette + light + camera + motion + film finish. Two styles on the same medium still
differ in the rest. A style is read for its craft only: never for a country, a person, a brand or a living artist's work."""
import json,os,re,sys,hashlib
R3=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); ROOT=os.path.dirname(R3); J=lambda p:json.load(open(p,encoding='utf8'))
H=lambda s,n: int(hashlib.md5(s.encode()).hexdigest(),16)%n
RULES=[ # first hit in the NAME wins, then first hit in the text
 ('thermal','thermal heat-camera infrared spectral'),('xray','x-ray xray radiograph radiography tomograph'),('hologram','hologram holographic holo radar'),('blueprint','blueprint cyanotype schematic drafting technical-drawing patent wayfinding orthographic'),
 ('wire','wireframe wire lattice contour contours topograph topographic string filament skeleton truss'),('voxel','voxel minecraft blocky brick lego cube cubes'),('pixel','pixel dither 8-bit 16-bit sprite crt terminal ascii'),
 ('stainedglass','stained-glass stained leadlight'),('mosaic','mosaic tesserae tile tiles pixelated zellige azulejo'),('embroidery','embroidery embroidered stitch stitches stitched handsewn sewn needle sashiko applique patchwork quilt jogakbo'),('knit','knit knitted knitting crochet yarn wool macrame braid basket rope'),
 ('tapestry','tapestry weave woven weaving loom lace rug carpet ikat twill textile textiles thread threads cloth fabric kente'),('batik','batik wax-resist block-print pattern patterns ornament textile-print folk mehndi'),('felt','felt flock fur fleece plush muppet puppet puppetry soft-toy'),('velvet','velvet silk satin curtain'),
 ('origami','origami folded fold folds crease paper-plane facet faceted'),('cardboard','cardboard corrugated kraft plywood'),('paper','paper papercut paper-cut cut-out cutout cutouts collage kirigami pop-up popup quilling layered silent-card'),('lowpoly','low-poly lowpoly polygon polygonal ps1 ps2'),
 ('ukiyo','ukiyo-e ukiyo woodblock woodcut linocut relief-print block'),('engraving','engraving engraved etching etched drypoint mezzotint intaglio hatching hatch crosshatch banknote scrimshaw scratchboard line-art line'),('comic','comic comics halftone manga pop-art ben-day newspaper cartoon'),('riso','riso risograph screenprint screen-print silkscreen poster duotone two-colour offset stencil letterpress bauhaus constructivist'),
 ('watercolor','watercolor watercolour wash ink-wash sumi aquarelle storybook ink'),('gouache','gouache tempera matte-painting flat-colour cubism fauvism'),('oil','oil impasto painterly painting expressionism impressionism renaissance baroque romanticism brush brushstroke canvas'),('pencil','pencil charcoal graphite sketch sketched whiteboard notebook doodle marker drawing drawn'),
 ('chalk','chalk chalkboard blackboard'),('pastel','pastel crayon powder pigment'),('fresco','fresco mural plaster stucco wall-painting graffiti'),('toon','anime cel cel-shaded toon animated animation vector flat kinetic typography type quiz'),
 ('neon','neon sodium sign led laser light-painting glow glowing plasma bioluminescent fluorescent'),('silhouette','silhouette shadow-puppet shadow shadows noir backlit-figure'),
 ('goldleaf','gold-leaf gilded gilt gold kintsugi icon illumination illuminated'),('brass','brass bronze copper clockwork clock gear gears horological chased iron steel metal foundry'),('enamel','enamel cloisonne badge pin'),('tintoy','tin tin-toy toy toys wind-up marklin retro-toy'),
 ('porcelain','porcelain ceramic ceramics china glaze glazed delft pottery'),('crackle','crackle craquelure raku crack cracks cracked wrinkle'),('marble','marble alabaster statue sculpture sculpted bust'),('stone','stone granite rock concrete brutalist architecture vault fossil carved ridge'),('wood','wood wooden timber carved carving veneer marquetry turned kerf bamboo'),
 ('glass','glass crystal prism lens optics optical refraction caustic caustics transparent translucent blown latticino bottle'),('ice','ice frost frozen snow glacier'),('iridescent','iridescent pearl oil-film soap bubble opal chrome mirror beetle polished'),('candy','candy jelly gummy sugar glossy neumorphic saas app interface product ui'),('wax','wax candle skin soap butter batter food'),('latex','latex balloon inflatable rubber vinyl'),
 ('lacquer','lacquer urushi piano-black resin amber liquid'),('leather','leather glove saddle hide'),('sand','sand dune desert salt grain grains dust erosion'),('clay','clay claymation plasticine stop-motion model miniature diorama replacement terracotta mud'),
]
RULES=[(m,set(w.split())) for m,w in RULES]
BYC={'Glass, Metal & Matter':['glass','brass','porcelain','iridescent','enamel','lacquer','marble'],'Nature & Science':['clay','ice','sand','watercolor','xray','stone','thermal','felt'],'Type & Motion Graphics':['toon','riso','candy','gouache','lowpoly'],'Cinema & Archive':['clay','silhouette','velvet','latex','leather','wood'],
 'Paint & Ink':['oil','watercolor','gouache','pastel','pencil'],'Paper & Print':['paper','riso','engraving','comic','ukiyo','cardboard'],'Data & Diagrams':['blueprint','candy','wire','toon','paper'],'Places & Worlds':['lowpoly','clay','stone','gouache','wood'],'Screens & Tech':['neon','hologram','pixel','candy','wire'],'Clay & Miniatures':['clay','felt','tintoy','wood'],
 'Light & Atmosphere':['neon','silhouette','glass','iridescent','goldleaf'],'Craft & Textile':['knit','tapestry','embroidery','batik','felt'],'Surreal & Dream':['iridescent','velvet','oil','latex','fresco']}
POST=[('sepia','newsreel sepia daguerreotype 1920s tintype albumen'),('bw','silent noir silver kino monochrome solarised mezzotint newsreel expressionist'),('vhs','vhs camcorder surveillance security crt tape broadcast television'),('grain','film archive archival documentary 16mm super8 photograph photography footage history grain'),('dither','dither ascii terminal'),('pixel','pixel 8-bit 16-bit'),('tilt','tilt-shift miniature tiltshift diorama'),('bloom','halation glow neon bloom luminous bioluminescent aurora laser'),('split','split-diopter riso offset chromatic anaglyph prism spectral'),('wide','widescreen cinemascope western epic trailer'),('flare','flash solar sun lens')]
CAM={'Track':'track','Push in':'push','Follow':'follow','Orbit':'orbit','Pull back':'pull','Locked':'locked','Overhead':'overhead','Tilt':'tilt','Pan':'pan','Fly through':'fly','Change focus':'rack','Handheld':'hand'}
HERO={'clay','felt','knit','embroidery','velvet','paper','origami','cardboard','wood','porcelain','crackle','tintoy','enamel','candy','wax','latex','leather','mosaic','stainedglass','tapestry','toon','ukiyo','engraving','comic','riso','watercolor','gouache','oil','pencil','chalk','pastel','blueprint','thermal','neon','lowpoly','goldleaf','fresco','lacquer','pixel','batik','iridescent'}
words=lambda t:set(re.findall(r'[a-z0-9][a-z0-9-]*',t.lower()))|{p for w in re.findall(r'[a-z0-9-]+',t.lower()) for p in w.split('-')}
def recipe(s):
    nm=words(s['name']); tx=words(s['text']); med=None; how='name'
    for src,h in ((nm,'name'),(tx,'text')):
        for m,w in RULES:
            if src&w: med,how=m,h; break
        if med: break
    c=s['continent']
    if how=='text' and s['source']=='cpp' and H(s['id'],3): med=None          # a word deep in a description is weak evidence
    if not med: how='family'; o=BYC.get(c) or next((v for k,v in BYC.items() if k.split()[0]==c.split()[0]),['clay','toon','paper']); med=o[H(s['id'],len(o))]
    f=s.get('facets',{}); cols=['Orange','Blue','Red','Teal','Gold','Neutral','Green','Pink','Violet']; lights=['Studio','Daylight','Reflected','Sunset','Transmitted','Backlit','Chiaroscuro','Night','Overcast','Firelight']
    allw=nm|tx; post=[p for p,w in POST if allw&set(w.split())][:2]
    sc={'Microscopic':1.7,'Macro':1.5,'Intimate':1.15,'Room':1.0,'Street':.85,'Landscape':.7,'Monumental':.6,'Cosmic':.5}.get(f.get('scale'),1)*(.82+.36*H(s['id']+'k',100)/100)
    return dict(id=s['id'],name=re.sub(r'^#\d+ ','',s['name']),family=c,status=s['status'],medium=med,why=how,hero=med in HERO,scale=round(sc,2),pal=f.get('colour') if f.get('colour') in cols else cols[H(s['id']+'c',9)],tint=round(.04+.10*H(s['id']+'t',100)/100,2),light=f.get('light') or lights[H(s['id']+'l',10)],
        cam=CAM.get(f.get('camera')) or list(CAM.values())[H(s['id']+'m',12)],move=f.get('movement') or 'Flow',step=2 if allw&{'stop-motion','claymation','twos','puppetry','puppet','anime'} else 1,post=post,near=s.get('near',[]),far=s.get('entangled',[]),mood=s['mood'],words=s['text'][:220])
def build():
    L=J(ROOT+'/channel/atlas/style_atlas.json')['styles']; out=[recipe(s) for s in L]; json.dump(out,open(R3+'/atlas/styles3d.json','w'),indent=0,ensure_ascii=False); return out
SHUT={'excluded','low-fit','needs-skill'}
def plan(path):
    """needs: {"id","shots":[{"k","cast":"words wanted on the people"|null,"world":"words","finish":"words","story":"words"}]}"""
    N=J(path); up=R3+'/atlas/used.json'; U=J(up) if os.path.exists(up) else {'films':[]}; U['films']=[x for x in U['films'] if x['id']!=N['id']]
    L=[s for s in J(R3+'/atlas/styles3d.json') if s['status'] not in SHUT]; old={i for f in U['films'] for i in f['styles']}; oldp={tuple(p) for f in U['films'] for p in f['pairs']}; lastm=[set(f['mediums']) for f in U['films'][-3:]]
    got=[]; mc={}; pairs=[]; out=[]
    def pick(want,role,avoid):
        q=words(want); best=None
        for s in L:
            if s['id'] in old or s['id'] in got or s['medium'] in avoid or (role=='cast' and not s['hero']): continue
            if any(tuple(sorted((s['medium'],a))) in oldp or tuple(sorted((s['medium'],a))) in pairs for a in avoid): continue
            v=3.0*(s['medium'] in q)+1.6*len(q&words(s['name']))+.45*len(q&words(s['words']))+.5*(s['why']=='name')-1.5*mc.get(s['medium'],0)-.5*sum(s['medium'] in m for m in lastm)+.3*H(N['id']+s['id'],100)/100
            if best is None or v>best[0]: best=(v,s)
        s=best[1]; got.append(s['id']); mc[s['medium']]=mc.get(s['medium'],0)+1; return s
    for sh in N['shots']:
        r={'k':sh['k']}; av=[]
        if sh.get('special'): r['special']=sh['special']; out.append(r); continue      # atlas/special.json: a look the owner keeps; it may repeat
        for role in ('cast','world','finish'):
            if sh.get(role):
                s=pick(sh[role],role,[] if role=='finish' else av); r[role]={k:s[k] for k in ('id','name','medium','scale','pal','tint','light','cam','move','step','post')}
                if role!='finish': av.append(s['medium'])
        if len(av)==2: pairs.append(tuple(sorted(av)))
        out.append(r)
    U['films'].append({'id':N['id'],'styles':got,'mediums':sorted(mc),'pairs':pairs}); json.dump(U,open(up,'w'),indent=1); json.dump(out,open(os.path.join(os.path.dirname(path),'plan.json'),'w'),indent=1,ensure_ascii=False); return out
if __name__=='__main__':
    a=sys.argv[1:]
    if a[0]=='build':
        import collections; o=build(); print(len(o),len({(x['medium'],x['scale'],x['pal'],x['light'],x['cam'],x['move'],tuple(x['post'])) for x in o}),'distinct recipes'); print(collections.Counter(x['medium'] for x in o).most_common()); print(collections.Counter(x['why'] for x in o))
    elif a[0]=='find':
        q=words(a[1]); [print(s['id'],s['name'],'|',s['medium'],s['pal'],s['light']) for s in sorted(J(R3+'/atlas/styles3d.json'),key=lambda s:-len(q&words(s['name']+' '+s['words']+' '+s['medium'])))[:12]]
    else:
        for r in plan(a[1]): print(r['k'],'SPECIAL '+r['special'] if r.get('special') else ' + '.join(f"{x}: {r[x]['name']} [{r[x]['medium']}/{r[x]['pal']}/{r[x]['light']}]" for x in ('cast','world','finish') if x in r))
