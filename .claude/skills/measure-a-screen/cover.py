import sys, json, runpy, statistics as st
import numpy as np
D = runpy.run_path(sys.argv[1])["D"]; rows=[]
for k,(kind,w,n,fr,bx) in D.items():
    M=np.zeros((1000,1000),bool); mid=np.zeros((1000,1000),bool)
    for x0,y0,x1,y1 in bx: M[int(y0*10):int(round(y1*10)),int(x0*10):int(round(x1*10))]=1
    cen=M[150:650,150:850].mean()*100
    edge=min([min(x0,100-x1) for x0,_,x1,_ in bx if x0>.2 and x1<99.8] or [0]), min([min(y0,100-y1) for _,y0,_,y1 in bx if y0>.2 and y1<99.8] or [0])
    rows.append((k,kind,round(M.mean()*100,1),round(cen,1),len(bx),w,n,fr,edge))
rows.sort(key=lambda r:r[2])
for r in rows: print(f"{r[0]:30s} {r[1]:14s} cover {r[2]:5.1f}  middle {r[3]:5.1f}  groups {r[4]:2d}  words {r[5]:3d} numbers {r[6]:3d} frames {r[7]:3d}  edge x{r[8][0]:.1f} y{r[8][1]:.1f}")
T=[r for r in rows if not r[0].startswith("OURS")]
f=lambda i,s=T:(st.median(r[i] for r in s), np.percentile([r[i] for r in s],25), np.percentile([r[i] for r in s],75))
if len(T)>1: print(len(T),"games; median (quarter..quarter): cover",f(2),"middle",f(3),"groups",f(4),"words",f(5),"numbers",f(6),"frames",f(7))
nc=[r for r in T if "cards" not in r[1]]
if len(nc)>1: print(len(nc),"without a hand of cards: cover",f(2,nc),"middle",f(3,nc),"words",f(5,nc),"numbers",f(6,nc),"frames",f(7,nc))
