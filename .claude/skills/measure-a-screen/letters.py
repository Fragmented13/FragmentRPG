# Letter heights on whole screens: reads words with tesseract on the full size picture (in memory), keeps sure ones,
# measures the ink height of capitals/digits/ascenders, and prints the smallest and the usual in 1/1000 of the screen's height.
import json, subprocess, io, sys, os
import numpy as np, cv2, pytesseract
from concurrent.futures import ThreadPoolExecutor
os.environ["OMP_THREAD_LIMIT"]="1"
TALL=set("ABCDEFGHIKLMNOPRSTUVWXYZbdfhkl0123456789"); LOW=set("gjpqy,;()Q")
def full(key, idx):
    d=json.load(open(f"ui/shots/{key}/app.json")); u=d["screenshots"][idx]["path_full"]
    r=subprocess.run(["curl","-sL","-m","40","-A","Mozilla/5.0",u],capture_output=True).stdout
    return cv2.imdecode(np.frombuffer(r,np.uint8),cv2.IMREAD_COLOR)
def words(im):
    H=im.shape[0]; s=2 if H<1300 else 1; big=cv2.resize(im,None,fx=s,fy=s,interpolation=cv2.INTER_CUBIC); g=cv2.cvtColor(big,cv2.COLOR_BGR2GRAY)
    out=[]
    for inv in (0,1):
        gg=255-g if inv else g
        t=pytesseract.image_to_data(gg,config="--psm 11 -l eng",output_type=pytesseract.Output.DICT)
        for i,w in enumerate(t["text"]):
            w=w.strip()
            if len(w)<3 or float(t["conf"][i])<82 or not any(c.isalpha() for c in w): continue
            x,y,ww,hh=t["left"][i],t["top"][i],t["width"][i],t["height"][i]
            if hh<8 or ww<hh*0.8: continue
            out.append((w,x/s,y/s,ww/s,hh/s))
    # one of each place
    keep=[]
    for o in out:
        if not any(abs(o[1]-k[1])<6 and abs(o[2]-k[2])<6 for k in keep): keep.append(o)
    return keep,H
def one(a):
    key,idx=a
    try:
        im=full(key,idx) if not key.startswith("/") else cv2.imread(key)
        k,H=words(im); hs=[]
        for w,x,y,ww,hh in k:
            c=set(w)
            if c&TALL and not c&LOW: hs.append((hh/H*1000,w))
        hs.sort(); 
        if not hs: return a,None
        v=[h for h,_ in hs]; q=lambda p: v[min(len(v)-1,int(p*len(v)))]
        return a,(H,len(k),round(v[0],1),round(q(.1),1),round(q(.5),1),round(q(.9),1),[f"{w}:{h:.0f}" for h,w in hs[:7]])
    except Exception as e: return a,repr(e)[:80]
sel=[l.split() for l in open(sys.argv[1]).read().splitlines() if l.strip()]
with ThreadPoolExecutor(2) as ex:
    for a,r in ex.map(one,[(k,int(i)) for k,i in sel]): print(a[0].split("/")[-1],a[1],r,flush=True)
