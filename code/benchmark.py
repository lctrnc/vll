# Latency benchmark. Needs ./vll, ./xl and stockholm.yuv, csgo.yuv, pan6.yuv (1280x720, YUV 4:2:0, 8 bit).
import subprocess as sp, math, csv, statistics as st
FPS=60000/1001; REP=5; LINKS=(100,250,500,1000,2500,10000)
def vll(f,l):
    r=[list(map(float,x.split(','))) for x in sp.run(['./vll',f+'.yuv','1280','720',str(l),'60','4','6'],capture_output=True,text=True,check=True).stdout.split()[1:]]
    return [x[2] for x in r],[x[3] for x in r],[x[4] for x in r],sum(x[5] for x in r),int(max(x[6] for x in r))
def x264(f,q,th,pr='ultrafast'):
    r=[list(map(float,x.split(','))) for x in sp.run(['./xl',f+'.yuv','1280','720',str(q),str(th),pr],capture_output=True,text=True,check=True).stdout.split()[1:]]
    return [x[1] for x in r],[x[2] for x in r],[x[3] for x in r],sum(x[4] for x in r),int(max(x[5] for x in r))
psnr=lambda s,n: 99. if s==0 else 10*math.log10(65025*921600*n/s)
def lat(by,e,d,g):
    fe=fl=fd=0;L=[]
    for i,(b,x,y) in enumerate(zip(by,e,d)):
        t=i*1000/FPS;fe=max(fe,t)+x;fl=max(fl,fe)+b*8/g/1000;fd=max(fd,fl)+y;L.append(fd-t)
    L.sort();return sum(L)/len(L),L[int(.95*len(L))],L[-1]
out=csv.writer(open('results/latency.csv','w'));out.writerow('clip,codec,setting,threads,rep,mbit_s,psnr_y,max_error,enc_ms,dec_ms'.split(',')+[f'{s}_{g}' for g in LINKS for s in('mean','p95','max')])
def rec(f,name,setg,th,fn):
    R=[]
    for k in range(REP):
        by,e,d,s,m=fn();n=len(by);row=[f,name,setg,th,k,round(sum(by)*8*FPS/n/1e6,2),round(psnr(s,n),2),m,round(st.mean(e),3),round(st.mean(d),3)]
        for g in LINKS: row+=[round(x,2) for x in lat(by,e,d,g)]
        out.writerow(row);R.append(row)
    M=[st.median(r[i] for r in R) for i in range(5,len(R[0]))];print(f'{f:9s} {name:15s} {setg:7s} t{th} {M[0]:6.1f} Mbit/s {M[1]:5.2f} dB err {M[2]:3.0f} enc {M[3]:5.2f} dec {M[4]:5.2f} | 1G mean {M[5+9]:6.2f} p95 {M[5+10]:6.2f} | 2.5G {M[5+12]:6.2f} | 100M {M[5]:7.1f}',flush=True)
for f in('stockholm','pan6','csgo'):
    for l in(0,2,5):
        rec(f,'VLL',f'e{l}',4,lambda:vll(f,l))
        if l==0:
            for pr in('ultrafast','superfast'):
                for th in(2,4): rec(f,'x264 '+pr,'qp0',th,lambda:x264(f,0,th,pr))
            continue
        by,e,d,s,m=vll(f,l);target=psnr(s,len(by));best=None
        for i in range(1,61):
            q=i/2;a=x264(f,q,2);p=psnr(a[3],len(a[0]))
            if best is None or abs(p-target)<best[0]: best=(abs(p-target),q)
            if p<target-1.5: break
        for pr in('ultrafast',):
            for th in(2,4): rec(f,'x264 '+pr,f'crf{best[1]:g}',th,lambda:x264(f,best[1],th,pr))
