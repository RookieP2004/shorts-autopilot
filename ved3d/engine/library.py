"""The asset library. Everything made for a film is kept; nothing is reused just because it is there.
  library.py list                      what is saved, with its tags
  library.py fit films/<id>/assets.json   for every asset a film needs: REUSE / VARIANT / NEW, with the reason
  library.py add <kind> <name> "<tags>" ["<views it is finished for>"] [film id]
An asset is REUSED only if it covers every hard requirement (what, where, era, mood, view). One gap = VARIANT (copy its builder,
change what differs, save under a new name). Two or more = NEW, built for this video. The old one is never edited."""
import json,os,sys
R_=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); P=R_+'/assets/library.json'; L=json.load(open(P)) if os.path.exists(P) else []
def fit(need):
    w=set(need['must'].lower().split()); v=set(need.get('views','').lower().split()); best=None
    for a in L:
        if a['kind']!=need['kind']: continue
        miss=sorted(w-set(a['tags'].lower().split()))+['view:'+x for x in sorted(v-set(a['views'].lower().split()))]; best=min(best or (99,None,None),(len(miss),a['name'],miss),key=lambda q:q[0])
    if best is None or best[0]>=2: return 'NEW','nothing fits' if best is None else f"closest is {best[1]}, missing {', '.join(best[2])}"
    return ('REUSE',best[1]) if best[0]==0 else ('VARIANT',f"of {best[1]}: {best[2][0]}")
if __name__=='__main__':
    c=sys.argv[1] if len(sys.argv)>1 else 'list'
    if c=='list': [print(f"{a['kind']:7}{a['name']:12}{a['tags']}  [{a['views']}]") for a in L]
    elif c=='fit': [print(f"{n['name']:22}{' '.join(fit(n)):s}") for n in json.load(open(sys.argv[2]))]
    elif c=='add':
        k,n,t=sys.argv[2:5]; L[:]=[a for a in L if (a['kind'],a['name'])!=(k,n)]; L.append(dict(kind=k,name=n,tags=t,views=sys.argv[5] if len(sys.argv)>5 else 'any',made_for=sys.argv[6] if len(sys.argv)>6 else '')); json.dump(L,open(P,'w'),indent=1)
