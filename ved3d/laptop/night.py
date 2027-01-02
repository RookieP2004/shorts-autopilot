"""Renders a prepared film on the owner's PC, only after his yes. Start it detached from Blender MCP (docs/laptop.md).
  python night.py --blender <blender.exe> --root <...\\Ved3D> --film <film> --shots 0,1,1/prev,2 --samples 8 --yes "<his own words>"
One shot at a time in a hidden background Blender at low priority; finished frames are skipped, so it can stop and go on any time.
Keeps the PC awake only while it runs. To stop: create the file <root>\\STOP. Progress: <root>\\night.json"""
import argparse,ctypes,json,os,subprocess,sys,time
a=argparse.ArgumentParser(); [a.add_argument('--'+x,required=True) for x in('blender','root','film','shots','yes')]; a.add_argument('--samples',default='8'); a.add_argument('--percent',default='100'); x=a.parse_args()
if len(x.yes.strip())<2: sys.exit('no permission, no render')
P=lambda *q:os.path.join(x.root,*q); ST=P('night.json'); STOP=P('STOP'); win=os.name=='nt'
def alive(pid):
    if not win:
        try: os.kill(pid,0); return True
        except OSError: return False
    return str(pid) in subprocess.run(['tasklist','/FI',f'PID eq {pid}','/NH'],capture_output=True,text=True,creationflags=0x08000000).stdout
if os.path.exists(ST):
    o=json.load(open(ST))
    if o.get('state')=='running' and alive(o['pid']): sys.exit(f"already rendering {o['film']}")      # never two at once on 4 GB
if os.path.exists(STOP): os.remove(STOP)
S=dict(film=x.film,pid=os.getpid(),state='running',his_words=x.yes,started=time.strftime('%Y-%m-%d %H:%M'),done=[],failed=[])
def note(**k): S.update(k,at=time.strftime('%H:%M')); json.dump(S,open(ST,'w'),indent=1)
if win: ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)
flags=dict(creationflags=0x08000000|0x00004000) if win else {}
out=P('frames',x.film); os.makedirs(out,exist_ok=True); note()
for s in x.shots.split(','):
    k,_,pv=s.partition('/'); note(now=s); code=1
    for go in range(2):                                            # one retry: a driver hiccup is common, a real bug is not fixed by more
        with open(P(x.film+'.log'),'a') as lg: p=subprocess.Popen([x.blender,'-b','--factory-startup','--python-exit-code','3','-P',P('engine','film.py'),'--',P('films',x.film),out,k,x.percent,x.samples]+([pv] if pv else []),stdout=lg,stderr=subprocess.STDOUT,**flags)
        while p.poll() is None:
            if os.path.exists(STOP): p.terminate(); p.wait(); note(state='stopped'); sys.exit('stopped')
            time.sleep(2)
        code=p.returncode
        if code==0: break
    S['done' if code==0 else 'failed'].append(s); note()
if win: ctypes.windll.kernel32.SetThreadExecutionState(0x80000000)
note(state='finished' if not S['failed'] else 'finished with errors',now='')
