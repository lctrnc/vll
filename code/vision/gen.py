import numpy as np,cv2,qrcode,json,random
from base import W,H
rng=np.random.default_rng(7);random.seed(7)
def w(fh,y):fh.write(y.astype(np.uint8).tobytes());fh.write(np.full(W*H//2,128,np.uint8).tobytes())
# QR secuenciales, uno distinto por cuadro; limpio (pantalla) y camara (perspectiva, luz, desenfoque, ruido)
def qr(i):
    q=qrcode.QRCode(version=10,error_correction=qrcode.constants.ERROR_CORRECT_M,box_size=1,border=4)
    q.add_data('%04d'%i+''.join(random.choice('ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789') for _ in range(200)));q.make(fit=False);return np.array(q.get_matrix()),q.data_list[0].data.decode()
Q=[qr(i) for i in range(60)];json.dump([q[1] for q in Q],open('qr.json','w'))
a=open('qr_limpio.yuv','wb');b=open('qr_camara.yuv','wb')
for m,_ in Q:
    n=len(m);s=10;im=np.where(np.kron(m,np.ones((s,s))),16,235).astype(np.uint8)
    y=np.full((H,W),235,np.uint8);x0=(W-n*s)//2;y0=(H-n*s)//2;y[y0:y0+n*s,x0:x0+n*s]=im;w(a,y)
    c=np.float32([[0,0],[W,0],[W,H],[0,H]]);d=np.float32([[150,60],[1120,20],[1180,690],[110,640]])
    z=cv2.warpPerspective(y,cv2.getPerspectiveTransform(c,d),(W,H),borderValue=90).astype(float)
    z=cv2.GaussianBlur(z,(0,0),1.2)*np.linspace(.55,.95,W)[None]+rng.normal(0,2.5,(H,W));w(b,z.clip(16,235).round())
# linea de produccion: chapa cepillada que avanza 6 px/cuadro, defectos chicos
L=W+6*60;base=128+cv2.GaussianBlur(rng.normal(0,1,(H,L)),(0,0),sigmaX=12,sigmaY=.6)*22
sano=base.copy();D=[]
for k in range(80):
    x=int(rng.integers(30,L-30));y=int(rng.integers(20,H-20))
    if any(abs(x-u)<30 and abs(y-v)<30 for u,v,*_ in D):continue
    c=int(rng.choice([12,20,30]));t=int(rng.choice([2,3,4]));base[y:y+t,x:x+t]-=c;D.append((x,y,c,t))
json.dump(D,open('def.json','w'))
for nom,z in(('defectos',base),('sana',sano)):
    r=np.random.default_rng(3);fh=open(nom+'.yuv','wb')
    for i in range(60):w(fh,(z[:,6*i:6*i+W]+r.normal(0,1.5,(H,W))).clip(16,235).round())
