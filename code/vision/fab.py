from base import *
import json,zxingcpp
G=json.load(open('qr.json'))
def qr(v):return sum(any(b.text==G[i] for b in zxingcpp.read_barcodes(Y(v[i]).copy())) for i in range(60))
for n in('qr_limpio','qr_camara'):
    f=n+'.yuv';o=np.fromfile(f,np.uint8).reshape(-1,F);print('##',n,'original lee',qr(o),'/60',flush=True)
    for l in(0,2,5,10,20,40):
        r=vll(f,l);print(f"VLL λ{l:<3d} {r['mb']:7.2f} Mb/s {r['psnr']:5.1f} dB lat {r['lat']:5.1f} ms lee {qr(r['v'])}/60",flush=True)
    for pr in('ultrafast','medium'):
        for q in(1,18,28,34,40,45,51):
            r=x264(f,q,pr);print(f"x264 {pr} crf{q:<3d} {r['mb']:7.2f} Mb/s {r['psnr']:5.1f} dB lat {r['lat']:5.1f} ms lee {qr(r['v'])}/60",flush=True)
D=json.load(open('def.json'))
def med(v):
    M=[]
    for i in range(1,60,3):
        y=Y(v[i]).astype(np.float32);bg=cv2.blur(y,(25,1))
        for k,(x,yy,c,t) in enumerate(D):
            u=x-6*i
            if 14<=u<W-18:M.append((c,(bg-y)[yy:yy+t,u:u+t].mean()))
    return np.array(M)
def rec(a,s):
    A=med(a);S=med(s);u=np.quantile(S[:,1],.99);return u,{int(c):round(100*(A[A[:,0]==c,1]>u).mean(),1) for c in(12,20,30)}
o=[np.fromfile(n+'.yuv',np.uint8).reshape(-1,F) for n in('defectos','sana')];print('## defectos original',rec(*o),flush=True)
for l in(0,2,5,10):
    a,s=vll('defectos.yuv',l),vll('sana.yuv',l);L=[('VLL λ%d'%l,a,s)]
    if l:
        for nm,key,pr in(('uf =datos','mb','ultrafast'),('uf =PSNR','psnr','ultrafast'),('medium =datos','mb','medium')):
            b=busca('defectos.yuv',key,a[key],pr);L.append((nm,b,x264('sana.yuv',b['crf'],pr)))
    for k,a,s in L:print(f"{k:14s} {a['mb']:6.1f} Mb/s {a['psnr']:5.1f} dB err{a['err']} lat {a['lat']:6.1f}",rec(a['v'],s['v']),flush=True)
