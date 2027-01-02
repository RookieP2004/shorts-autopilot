"""Builds docs/method-3d.md from the 2D method: steps 1-3, 7 and 9 keep the 2D wording where nothing visual changes (so the two stay easy
to merge), and steps 4, 5, 6 and 8 are rewritten for Blender. Run again after the 2D method changes."""
import os,re
R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); s=open(R+'/docs/method.md',encoding='utf8').read()
part=lambda n:re.search(rf'(## Step {n}\..*?)(?=\n---\n|\n## Never)',s,re.S).group(1).rstrip()
H=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'method_parts.md'),encoding='utf8').read(); sec=dict(re.findall(r'<!--(\w+)-->\n(.*?)(?=\n<!--|\Z)',H,re.S)); sub=lambda t:t.replace('jobs/2026-12-25-standard','ved3d/films/2027-01-02-m1-summit').replace('production map, layers L1-L2','production-map-3d, layers L1-L2')
out=[sec['head']]+[sub(part(1))+'\n\n'+sec['x1'],sub(part(2))+'\n\n'+sec['x2'],part(3)+'\n\n'+sec['x3'],sec['s4'],sec['s5'],sec['s6'],part(7).replace('jobs/<id>/shots/cues.py','ved3d/films/<id>/cues.py')+'\n\n'+sec['x7'],sec['s8'],part(9)+'\n\n'+sec['x9'],sec['never']+'\n'+s[s.index('## Never'):].split('\n',1)[1]]
open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'method-3d.md'),'w',encoding='utf8').write('\n\n---\n\n'.join(x.strip() for x in out)+'\n')
