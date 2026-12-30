from rec import *
import statistics as st
for nom,w,h in(('caras40.yuv',40,48),('caras26.yuv',26,32)):
    pos=clip(nom,w,h,2.);print('##',nom)
    for k,fn in [('VLL λ%d'%l,lambda l=l:vll(nom,l)) for l in(8,10,14,20)]+[('x264 crf%d'%q,lambda q=q:x264(nom,q)) for q in(18,20,22,24,26,28,30)]:
        R=[fn() for _ in range(5)];r=R[0];L=[x['lat'] for x in R];print(f"{k:12s}{r['mb']:6.1f} Mb/s {r['psnr']:.1f} dB err{r['err']} lat {st.mean(L):.2f}±{st.pstdev(L):.2f}",eva(r['v'],pos,w,h),flush=True)
