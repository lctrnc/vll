import sys,json;from base import *
import onnxruntime as ort
S=ort.InferenceSession('yolo.onnx');inp=S.get_inputs()[0].name
def yolo(im,th=.25):
    c=np.full((640,640,3),114,np.uint8);c[140:500]=cv2.resize(im,(640,360),interpolation=cv2.INTER_AREA)
    p=S.run(None,{inp:c[:,:,::-1].transpose(2,0,1)[None].astype(np.float32)/255})[0][0].T
    k=p[:,4:].argmax(1);s=p[:,4:].max(1);m=s>th;b=p[m,:4];k=k[m];s=s[m]
    b=np.c_[b[:,:2]-b[:,2:]/2,b[:,2:]]
    if not len(b):return []
    i=np.array(cv2.dnn.NMSBoxes((b+np.c_[k*2000,k*0,k*0,k*0]).tolist(),s.tolist(),th,.5)).ravel()
    return [(int(k[j]),*map(float,b[j])) for j in i]
FD=cv2.FaceDetectorYN.create('yunet.onnx','',(W,H),.6,.3,5000)
def cara(im):
    r=FD.detect(im)[1];return [] if r is None else [(0,*map(float,x[:4])) for x in r]
def iou(a,b):
    x=max(0,min(a[1]+a[3],b[1]+b[3])-max(a[1],b[1]));y=max(0,min(a[2]+a[4],b[2]+b[4])-max(a[2],b[2]));i=x*y
    return i/(a[3]*a[4]+b[3]*b[4]-i+1e-9)
def f1(R,D):
    tp=n=0
    for r,d in zip(R,D):
        u=set();n+=len(r)+len(d)
        for a in r:
            c=[(iou(a,b),j) for j,b in enumerate(d) if j not in u and b[0]==a[0]]
            if c and max(c)[0]>=.5:u.add(max(c)[1]);tp+=1
    return 200*tp/max(n,1)
IX=range(1,60,4)
def run(fn,v):return [fn(bgr(v[i])) for i in IX]
for n in('multitud','peatones','auto','ciudad'):
    f=n+'.yuv';o=np.fromfile(f,np.uint8).reshape(-1,F)
    T=[('objetos',yolo)]+([('caras',cara)] if n in('multitud','peatones') else [])
    R={t:run(fn,o) for t,fn in T};print('##',n,{t:round(np.mean([len(x) for x in R[t]]),1) for t in R},flush=True)
    for l in(0,2,5,10):
        a=vll(f,l);L=[('VLL λ%d'%l,a)]
        if l:L+=[('x264 uf =datos',busca(f,'mb',a['mb'])),('x264 uf =PSNR',busca(f,'psnr',a['psnr'])),('x264 medium =datos',busca(f,'mb',a['mb'],'medium'))]
        for k,r in L:print(f"{k:20s} {r['mb']:6.1f} Mb/s {r['psnr']:5.1f} dB err{r['err']:3d} lat {r['lat']:6.1f} ms",{t:round(f1(R[t],run(fn,r['v'])),1) for t,fn in T},flush=True)
