"""Special styles: looks the owner asked to keep and to see often. They have their own place on the map (atlas/special.json), may repeat, and are
not drawn from the 920. film.py runs them when a shot in plan.json has "special": "<name>".

home (owner, 2027-01-02, from the toast film): soft painted-toy rooms inside Ved's home. The models keep their own plain materials: matte walls,
gentle bumps, a little shine only on hair, glaze, metal and eyes. No style surface, no outline, no ladder texture on top. One warm key from
the left, a cool rim, a bright room, and a camera that stays close and follows one thing."""
HOME={'key':((-3.0,-4.2,4.0),(0,0,1.1),330,1.3,(1,.86,.68)),'fill':((3.4,-4.2,1.8),(0,0,1.1),75,3,(.72,.82,1)),'rim':((2.4,1.7,3.6),(-.2,-.1,1.3),230,1.0,(.72,.86,1)),
 'rim2':((-2.2,1.9,2.9),(-.3,0,1.4),170,.9,(1,.80,.52)),'win':((-1.35,2.3,2.1),(-.6,-.8,.6),55,1.0,(.80,.92,1)),'bgl':((0,-.6,5.6),(0,2.6,2.4),120,2.5,(1,.90,.76))}
def special_home(k,d):
    """d['home'] may scale a light ({'bgl':1.5}) or move the whole rig ({'at':(x,y,z)}) for another room"""
    h=d.get('home',{}); at=Vector(h.get('at',(0,0,0)))
    for n,(l,to,pw,sz,col) in HOME.items(): area(n,Vector(l)+at,Vector(to)+at,pw*h.get(n,1),sz,col)
    W_=S.world or bpy.data.worlds.new('w'); S.world=W_; W_.use_nodes=True; g=next(x for x in W_.node_tree.nodes if x.type=='BACKGROUND'); g.inputs[0].default_value=(.55,.52,.50,1); g.inputs[1].default_value=.32
    r=S.render; r.use_motion_blur=not d.get('noblur'); r.motion_blur_shutter=.45; S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'; S.view_settings.exposure=.08+h.get('ex',0)
SPECIAL={'home':special_home}
