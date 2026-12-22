import sys, collections, traceback, time
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.dirname(__import__("os").path.abspath(__file__))))
import rules_d20 as M
M.setting("SET","play"); M.setting("GROWTH","2"); M.setting("LOOT","1")
for a in sys.argv[3:]:
    M.setting(*a.split("=",1))
n, kind = int(sys.argv[1]), sys.argv[2]
M.written_party(kind)
g=collections.Counter(); wins=0
rng=M.Rng(77); seen=[]; t0=time.process_time()
for i in range(n):
    try:
        r=M.run(kind,rng,2,seen)
    except Exception:
        traceback.print_exc(); break
    wins+=r["cleared"]==27
    lt=r["state"]["loot"]
    if n <= 8: print(r["cleared"], {s:(len(x["die"]),x["charm"],x["weapon"]) for s,x in lt["seats"].items()}, "stones left",len(lt["stones"]),"spare",len(lt["charms"])+len(lt["weapons"]),"bag",lt["bag"],"gold",lt["gold"])
for f in seen:
    for k,v in f[2].get("g",{}).items(): g[k]+=v
print(wins,"of",n,";",len(seen),"fights; %.2f s CPU a run"%((time.process_time()-t0)/n))
f=float(len(seen))
print({k:round(v/f,3) for k,v in sorted(g.items(),key=lambda x:-x[1]) if k.startswith(("rune","bottle","thrown","called","pocket","last act","ribbon","rose","wand","read out","runes"))})
