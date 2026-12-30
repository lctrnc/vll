# Per-frame sizes and median times used in Figure 2. Same requirements as benchmark.py.
import subprocess as sp,json,statistics as st
def med(c,ib,ie,idd):
    X=[[list(map(float,l.split(','))) for l in sp.run(c,capture_output=True,text=True,check=True).stdout.split()[1:]] for _ in range(5)]
    n=range(len(X[0]));return [r[ib] for r in X[0]],[st.median(x[i][ie] for x in X) for i in n],[st.median(x[i][idd] for x in X) for i in n]
D={}
for e,q in(('0','0'),('5','14')):
    D['VLL'+e]=med(['./vll','stockholm.yuv','1280','720',e,'60','4','6'],2,3,4);D['x264'+e]=med(['./xl','stockholm.yuv','1280','720',q,'2','ultrafast'],1,2,3)
json.dump(D,open('results/frames.json','w'))
