"""The 3D Style Map as one page: build_map.py <proof dir> <out.html>"""
import json,sys,os,glob,base64,cv2
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); J=lambda p:json.load(open(p,encoding='utf8')); A={s['id']:s for s in J(R+'/../channel/atlas/style_atlas.json')['styles']}; U={i:f['id'] for f in J(R+'/atlas/used.json')['films'] for i in f['styles']}
im={}
for f in sorted(glob.glob(sys.argv[1]+'/*.jpg')): a=cv2.imread(f); im[os.path.basename(f)[3:-4]]='data:image/jpeg;base64,'+base64.b64encode(cv2.imencode('.jpg',a,[1,80])[1]).decode()
fam=sorted({s['continent'] for s in A.values()}); S=[]; ids={s['id']:i for i,s in enumerate(J(R+'/atlas/styles3d.json'))}
for s in J(R+'/atlas/styles3d.json'): a=A[s['id']]; S.append([s['name'],fam.index(s['family']),s['medium'],s['pal'],s['light'],s['cam'],s['move'],s['scale'],s['step'],a['lat'],a['lon'],U.get(s['id'],''),int(s['status'] in('excluded','low-fit','needs-skill')),[ids[i] for i in s['near'] if i in ids][:5],[ids[i] for i in s['far'] if i in ids][:2],int(s['hero'])])
fam.append('Special: kept and repeated')
for x in J(R+'/atlas/special.json'):                          # the owner's own picks: real dots on the globe, counted with the rest
    g=x['globe']; S.append([x['name'],len(fam)-1,x['id'].split(':')[1],g['pal'],g['light'],g['cam'],g['move'],1.0,1,g['lat'],g['lon'],'',2,[ids[i] for i in g['near'] if i in ids],[ids[i] for i in g['far'] if i in ids],1]); im[x['id'].split(':')[1]]='data:image/jpeg;base64,'+base64.b64encode(open(R+'/map/special-'+x['id'].split(':')[1]+'.jpg','rb').read()).decode()
t=open(R+'/map/page.html',encoding='utf8').read().replace('/*SPECIAL*/','data:image/jpeg;base64,'+base64.b64encode(open(R+'/map/special-home.jpg','rb').read()).decode()).replace('/*DATA*/',f'const F={json.dumps(fam)},S={json.dumps(S,ensure_ascii=False)},IM={json.dumps(im)};'.replace('</','<\\/')); open(sys.argv[2],'w',encoding='utf8').write(t); print(len(S),len(im),len(t)//1024,'KB')
