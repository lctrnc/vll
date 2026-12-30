from base import *
import json,zxingcpp,statistics as st
g1=json.load(open('g2.json'));CL={'qr_limpio':[[t] for t in json.load(open('qr.json'))],'qr_denso':None,'muro':g1['muro'],'color':g1['color'],'girado':g1['girado']}
def rd(im,z=1):
    if z>1:im=cv2.resize(im,None,fx=z,fy=z,interpolation=cv2.INTER_NEAREST)
    return [b.text for b in zxingcpp.read_barcodes(im.copy(),formats=zxingcpp.BarcodeFormat.QRCode)]
def lee(n,v,G):
    ok=tot=0
    for i in range(0,60,6):
        f=v[i];y=Y(f)
        if n=='muro':
            T=[]
            for j in range(21):a,b=8+(j//7)*230,4+(j%7)*182;T+=rd(cv2.copyMakeBorder(y[a:a+181,b:b+181],8,8,8,8,cv2.BORDER_CONSTANT,value=235),4)
        elif n=='color':T=rd(y)+[t for k in(0,1) for t in rd(cv2.copyMakeBorder(f[W*H+k*W*H//4:][:W*H//4].reshape(H//2,W//2),8,8,8,8,cv2.BORDER_CONSTANT,value=235),2)]
        else:T=rd(y,2 if n=='girado' else 1)
        tot+=len(G[i]);ok+=len(set(T)&set(G[i]))
    return f'{ok}/{tot}'
def med(c,ib,ie,idd,im,isse,key=None):
    R=[rows(c) for _ in range(5)];r=R[0];n=len(r)
    E=st.mean(st.mean(x[ie] for x in q) for q in R);D=st.mean(st.mean(x[idd] for x in q) for q in R)
    L=[lat([x[ib] for x in q],[x[ie] for x in q],[x[idd] for x in q]) for q in R]
    return dict(kb=sum(x[ib] for x in r)/n/1000,mb=sum(x[ib] for x in r)*8*FPS/n/1e6,e=E,d=D,lat=st.mean(L),sd=st.pstdev(L),err=int(max(x[im] for x in r)),fps=1000/max(E,D))
for n,G in CL.items():
    f=n+'.yuv';o=np.fromfile(f,np.uint8).reshape(-1,F)
    if n=='qr_denso':G=[rd(Y(x)) for x in o]
    print('##',n,'original lee',lee(n,o,G) if G else '-',flush=True)
    A=[('VLL',['./vll',f,'1280','720','0','60','4','6','q.yuv'],(2,3,4,6,5)),('x264 uf sin perd',['./xo',f,'1280','720','0','2','ultrafast','q.yuv'],(1,2,3,5,4))]
    A+=[('AV1 pant sin perd',['./aoml',f,'1280','720','0','10','1','q.yuv'],(1,2,3,5,4)),('AV1 pant cq20',['./aoml',f,'1280','720','20','10','1','q.yuv'],(1,2,3,5,4)),('AV1 pant cq45',['./aoml',f,'1280','720','45','10','1','q.yuv'],(1,2,3,5,4)),('AV1 pant cq63',['./aoml',f,'1280','720','63','10','1','q.yuv'],(1,2,3,5,4)),('x264 uf crf28',['./xo',f,'1280','720','28','2','ultrafast','q.yuv'],(1,2,3,5,4)),('x264 uf crf40',['./xo',f,'1280','720','40','2','ultrafast','q.yuv'],(1,2,3,5,4))]
    for k,c,ix in A:
        r=med(c,*ix);v=np.fromfile('q.yuv',np.uint8).reshape(-1,F)
        print(f"{k:18s}{r['kb']:8.2f} kB/cuadro {r['mb']:7.2f} Mb/s err{r['err']:3d} cod {r['e']:5.2f} dec {r['d']:5.2f} lat {r['lat']:6.2f}±{r['sd']:.2f} max {r['fps']:5.0f} fps lee {lee(n,v,G) if G else '-'}",flush=True)
