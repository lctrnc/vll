import numpy as np,cv2,qrcode,random,json
from base import W,H
random.seed(9);rng=np.random.default_rng(9);AL='ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789';N=60
def qr(tag,n=4200,v=40,ec=qrcode.constants.ERROR_CORRECT_L,b=2):
    q=qrcode.QRCode(version=v,error_correction=ec,box_size=1,border=b,mask_pattern=3);t=tag+''.join(random.choices(AL,k=n-len(tag)));q.add_data(t);q.make(fit=False);return np.where(np.array(q.get_matrix()),16,235).astype(np.uint8),t
def w(fh,y,c=None):fh.write(y.tobytes());fh.write((np.full(W*H//2,128,np.uint8) if c is None else c).tobytes())
G={}
f=open('muro.yuv','wb');g=[]
for i in range(N):
    y=np.full((H,W),235,np.uint8);l=[]
    for j in range(21):
        m,t=qr('%02d%02d'%(i,j));a,b=8+(j//7)*230,4+(j%7)*182;y[a:a+181,b:b+181]=m;l.append(t)
    w(f,y);g.append(l)
G['muro']=g
f=open('color.yuv','wb');g=[]
for i in range(N):
    y=np.full((H,W),235,np.uint8);m,t=qr('Y%02d'%i);m=np.kron(m,np.ones((3,3),np.uint8));y[88:88+543,368:368+543]=m;l=[t];c=[]
    for k in 'UV':
        m,t=qr(k+'%02d'%i,b=1);z=np.full((H//2,W//2),235,np.uint8);m=np.kron(m,np.ones((2,2),np.uint8));z[1:359,141:499]=m;c.append(z);l.append(t)
    w(f,y,np.concatenate(c));g.append(l)
G['color']=g
f=open('girado.yuv','wb');g=[]
for i in range(N):
    m,t=qr('%04d'%i,b=4);n=len(m);s=np.float32([[0,0],[n,0],[n,n],[0,n]]);r=np.radians(12);R=np.array([[np.cos(r),-np.sin(r)],[np.sin(r),np.cos(r)]]);d=np.float32((s-n/2)@R.T*3.1+[W/2,H/2])
    big=np.kron(m,np.ones((8,8),np.uint8));w(f,cv2.warpPerspective(big,cv2.getPerspectiveTransform(s*8,d),(W,H),flags=cv2.INTER_AREA,borderValue=235));g.append([t])
G['girado']=g
json.dump(G,open('g2.json','w'))
# QR version 40, uno por cuadro, 3 muestras por modulo
random.seed(5);f=open('qr_denso.yuv','wb')
for i in range(N):
    q=qrcode.QRCode(version=40,error_correction=qrcode.constants.ERROR_CORRECT_M,box_size=1,border=2)
    q.add_data('%04d'%i+''.join(random.choice(AL) for _ in range(3300)));q.make(fit=False)
    m=np.where(np.kron(np.array(q.get_matrix()),np.ones((3,3))),16,235).astype(np.uint8);n=m.shape[0];y=np.full((H,W),235,np.uint8);y[(H-n)//2:(H-n)//2+n,(W-n)//2:(W-n)//2+n]=m;w(f,y)
