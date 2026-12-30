import numpy as np,subprocess as sp,cv2,math,os
W,H,F=1280,720,1382400;FPS=60000/1001
def lat(by,e,d,g=1000):
    fe=fl=fd=0;s=0
    for i,(b,x,y) in enumerate(zip(by,e,d)):t=i*1000/FPS;fe=max(fe,t)+x;fl=max(fl,fe)+b*8/g/1000;fd=max(fd,fl)+y;s+=fd-t
    return s/len(by)
def rows(c):return [list(map(float,x.split(','))) for x in sp.run(c,capture_output=True,text=True,check=True).stdout.split()[1:]]
def res(r,ib,ie,idd,isse,im,out):
    n=len(r);s=sum(x[isse] for x in r);return dict(mb=sum(x[ib] for x in r)*8*FPS/n/1e6,psnr=99. if s==0 else 10*math.log10(65025*W*H*n/s),err=int(max(x[im] for x in r)),lat=lat([x[ib] for x in r],[x[ie] for x in r],[x[idd] for x in r]),v=np.fromfile(out,np.uint8).reshape(-1,F))
def vll(f,l):return res(rows(['./vll',f,'1280','720',str(l),'60','4','6','o.yuv']),2,3,4,5,6,'o.yuv')
def x264(f,q,pr='ultrafast'):return res(rows(['./xo',f,'1280','720',str(q),'2',pr,'o.yuv']),1,2,3,4,5,'o.yuv')
def busca(f,key,val,pr='ultrafast'):# crf que iguala datos ('mb') o PSNR ('psnr')
    lo,hi=.5,51.
    for _ in range(8):
        m=(lo+hi)/2;r=x264(f,m,pr)
        if r[key]>val:lo=m
        else:hi=m
    r=x264(f,lo,pr);r2=x264(f,hi,pr);r=r if abs(math.log(r[key]/val))<abs(math.log(r2[key]/val)) else r2;r['crf']=round(lo,1);return r
def bgr(f):return cv2.cvtColor(f.reshape(H*3//2,W),cv2.COLOR_YUV2BGR_I420)
Y=lambda f:f[:W*H].reshape(H,W)
