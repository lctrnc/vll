from base import *
import json
D=json.load(open('def.json'))
def med(v):
    M=[]
    for i in range(1,60,3):
        y=Y(v[i]).astype(np.float32);bg=cv2.blur(y,(25,1))
        for k,(x,yy,c,t) in enumerate(D):
            u=x-6*i
            if 14<=u<W-18:M.append((c,(bg-y)[yy:yy+t,u:u+t].mean()))
    return np.array(M)
