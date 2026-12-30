from base import *
import glob,re,collections
P=collections.defaultdict(dict)
for f in glob.glob('orl/**/*.*',recursive=True):
    m=re.search(r's(\d+)[/_](\d+)\.(pgm|bmp|png|jpg)$',f)
    if m:P[int(m[1])][int(m[2])]=cv2.imread(f,0)
ids=sorted(P);assert len(ids)==40,len(ids);A=P[1][1].shape;print('personas',len(ids),'foto',A)
SF=cv2.FaceRecognizerSF.create('sface.onnx','')
# Alineacion: se busca la cara en la foto original limpia y se usan los mismos puntos en todos los codecs
FD=cv2.FaceDetectorYN.create('yunet.onnx','',(276,336),.5,.3,10)
def pts(g):
    r=FD.detect(cv2.cvtColor(cv2.resize(g,(276,336),interpolation=cv2.INTER_CUBIC),cv2.COLOR_GRAY2BGR))[1]
    return None if r is None else r[0]
def emb(g,p):
    b=cv2.cvtColor(cv2.resize(g,(276,336),interpolation=cv2.INTER_CUBIC),cv2.COLOR_GRAY2BGR)
    e=SF.feature(SF.alignCrop(b,p[None])).ravel().copy();return e/np.linalg.norm(e)
PT={(i,k):pts(P[i][k]) for i in ids for k in range(1,11)};print('sin cara detectada',sum(v is None for v in PT.values()))
gal=[(i,emb(P[i][k],PT[i,k])) for i in ids for k in range(1,6) if PT[i,k] is not None];GI=np.array([g[0] for g in gal]);GE=np.array([g[1] for g in gal])
def clip(nom,w,h,s):
    rng=np.random.default_rng(1);fh=open(nom,'wb');pos=[];bg=(110+cv2.GaussianBlur(rng.normal(0,1,(H,W+200)),(0,0),3)*60).clip(30,200)
    for t in range(60):
        k=6+t//12;y=bg[:,2*t:2*t+W].copy();c=[]
        for j,i in enumerate(ids):
            x=60+(j%8)*145+int(round(12*math.sin(t*.35+j)));yy=12+(j//8)*140+int(round(7*math.cos(t*.45+j*2)))
            y[yy:yy+h,x:x+w]=cv2.resize(P[i][k],(w,h),interpolation=cv2.INTER_AREA);c.append((i,k,x,yy))
        fh.write((y+rng.normal(0,s,(H,W))).clip(16,235).round().astype(np.uint8).tobytes());fh.write(np.full(W*H//2,128,np.uint8).tobytes());pos.append(c)
    return pos
def eva(v,pos,w,h):
    r=[];gen=[];imp=[]
    for t in range(2,60,4):
        y=Y(v[t])
        for i,k,x,yy in pos[t]:
            if PT[i,k] is None:continue
            s=GE@emb(cv2.resize(y[yy:yy+h,x:x+w],(92,112),interpolation=cv2.INTER_CUBIC),PT[i,k])
            m=np.array([s[GI==q].max() for q in ids]);r.append(ids[m.argmax()]==i);gen.append(m[ids.index(i)]);imp+=[m[q] for q in range(40) if ids[q]!=i]
    u=np.quantile(imp,.999);return f"identifica {100*np.mean(r):5.1f}%  verifica@0,1% {100*np.mean(np.array(gen)>u):5.1f}%  n={len(r)}"
if __name__=='__main__':
    for nom,w,h in(('caras92.yuv',92,112),('caras40.yuv',40,48),('caras26.yuv',26,32)):
        pos=clip(nom,w,h,2.);o=np.fromfile(nom,np.uint8).reshape(-1,F);print('##',nom,'original',eva(o,pos,w,h),flush=True)
        if w==92:cv2.imwrite('/tmp/c.png',Y(o[30]))
        for l in(0,2,5,10,20):
            a=vll(nom,l);L=[('VLL λ%d'%l,a)]
            L+=[('  x264 sin perdida',x264(nom,0))] if l==0 else [('  x264 =PSNR',busca(nom,'psnr',a['psnr'])),('  x264 =datos',busca(nom,'mb',a['mb']))]
            for k,r in L:print(f"{k:20s}{r['mb']:7.1f} Mb/s {r['psnr']:5.1f} dB lat {r['lat']:5.1f} ms",eva(r['v'],pos,w,h),flush=True)
        for q in(34,40,45):
            r=x264(nom,q);print(f"  x264 crf{q}        {r['mb']:7.1f} Mb/s {r['psnr']:5.1f} dB lat {r['lat']:5.1f} ms",eva(r['v'],pos,w,h),flush=True)
