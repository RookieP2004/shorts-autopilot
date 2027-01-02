"""Is this film new, or an old one in new clothes? (owner, 2027-01-02: "don't make this video the watermark for other videos...
video should be made from the formula which made this one")
  python3 ved3d/engine/fresh.py <film dir>
Compares design.json, shots.py, plan.json and needs with every earlier 3D film. Fails on a repeat; the film goes back to step 1 or 4.
A special style (atlas/special.json, such as "home") may repeat; its stories, camera plans and jokes may not."""
import glob,json,os,re,sys
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASK={'opening':'what the first 2 seconds show','spine':'the thing the whole story follows','analogy':'what the hard idea is compared to','joke':'the silent joke','payoff':'the last picture and its line','journey':'the places in order','weather':'light, season and time of day','cameras':'the 3 camera ideas that belong to this film only','ved':"Ved's role, clothes and prop",'numbers':'how the numbers are shown'}
W=lambda t:set(re.findall(r'[a-z]{4,}',t.lower()))-set('this that with from into then them their while over under onto through which where when very same each ved shot camera film'.split())
def code(d):
    p=d+'/shots.py'; t=open(p,encoding='utf8').read() if os.path.exists(p) else ''; t=re.sub(r'""".*?"""|#.*','',t,flags=re.S); k=re.findall(r'[A-Za-z_]\w*|\d+\.?\d*|\.\d+',t); return {tuple(k[i:i+12]) for i in range(len(k)-11)}
def J(d,n,z): p=f'{d}/{n}'; return json.load(open(p,encoding='utf8')) if os.path.exists(p) else z
ids=lambda d:{r[q]['id'] for r in J(d,'plan.json',[]) for q in('cast','world','finish') if r.get(q)}
def check(d):
    d=os.path.abspath(d); bad=[]; me=J(d,'design.json',{}); old=[x for x in sorted(glob.glob(R+'/films/*')) if os.path.abspath(x)!=d and not os.path.basename(x).startswith('_')]
    for k,v in ASK.items():
        if len(me.get(k,''))<12: bad.append(f'design.json: write "{k}" ({v})')
    c=code(d)
    for o in old:
        n=os.path.basename(o); q=code(o)
        if c and len(c&q)/len(c)>.12: bad.append(f'{len(c&q)/len(c):.0%} of the shot code is taken from {n} (max 12%): stage it from the story, not from that file')
        if ids(d)&ids(o): bad.append(f'styles already used in {n}: '+', '.join(sorted(ids(d)&ids(o))[:6]))
        od=J(o,'design.json',{}); same=[k for k in ASK if me.get(k) and od.get(k) and len(W(me[k])&W(od[k]))>=max(2,.4*len(W(me[k])))]
        if same: bad.append(f'same idea as {n}: '+', '.join(same))
    return bad
if __name__=='__main__':
    b=check(sys.argv[1]); print('FRESH: PASS' if not b else 'FRESH: FAIL\n- '+'\n- '.join(b)); sys.exit(bool(b))
