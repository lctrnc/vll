import csv,statistics as st,collections,math,sys
import matplotlib;matplotlib.use('Agg');import matplotlib.pyplot as plt
plt.rcParams.update({'font.size':9,'font.family':'DejaVu Sans','axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#888','axes.grid':True,'grid.color':'#e6e6e6','axes.axisbelow':True})
B,O,G='#2a6fb0','#d9732b','#9aa3ab'
R=collections.defaultdict(list)
for r in csv.DictReader(open('results/latency.csv')):R[r['clip'],r['codec'],r['setting'],r['threads']].append(r)
med=lambda k,c:st.median(float(x[c]) for x in R[k])
P=[]
for clip in('stockholm','pan6','csgo'):
    ks=[k for k in R if k[0]==clip];v={k[2]:k for k in ks if k[1]=='VLL'};u=[k for k in ks if k[1]=='x264 ultrafast']
    rest=[]
    for k in u:
        if k[2] not in rest:rest.append(k[2])
    for e,q in zip(('e0','e2','e5'),rest):
        b=min((k for k in u if k[2]==q),key=lambda k:med(k,'mean_1000'));P.append((clip,e[1:],v[e],b))
N={'stockholm':'City','pan6':'City $\\times$6','csgo':'Game'};NF={'stockholm':'City','pan6':'City x6','csgo':'Game'}
f=open('table.tex','w');last=None;fr=lambda v:'%.0f'%v if v>=10 else '%.1f'%v
for c,e,a,b in P:
    if last and last!=c:f.write('\\midrule\n')
    last=c;p=lambda k:'exact' if med(k,'psnr_y')>98 else '%.1f'%med(k,'psnr_y')
    f.write('%s & %s & %s & %s & %s & %s & %s & %.0f & %.1f & %.1f & $-$%.0f\\%%\\\\\n'%(N[c] if e=='0' else '',e,fr(med(a,'mbit_s')),fr(med(b,'mbit_s')),p(a),p(b),e,med(b,'max_error'),med(a,'mean_1000'),med(b,'mean_1000'),100-100*med(a,'mean_1000')/med(b,'mean_1000')))
    print(c,e,b[2],'t'+b[3],'mean %.2f/%.2f p95 %.2f/%.2f max %.2f/%.2f | 500 %.1f/%.1f 250 %.1f/%.1f 2.5G %.2f/%.2f 10G %.2f/%.2f enc %.2f/%.2f dec %.2f/%.2f'%tuple(z for m in('mean_1000','p95_1000','max_1000','mean_500','mean_250','mean_2500','mean_10000','enc_ms','dec_ms') for z in(med(a,m),med(b,m))),'rep',[round(float(x['mean_1000']),2) for x in R[a]],[round(float(x['mean_1000']),2) for x in R[b]])
f.close()
fig,ax=plt.subplots(figsize=(6.6,3.7));y=0;T=[];L=[]
for c,e,a,b in P:
    for k,col,nm in((a,B,'VLL'),(b,O,'x264')):
        en,de,m=med(k,'enc_ms'),med(k,'dec_ms'),med(k,'mean_1000');tr=max(0,m-en-de)
        ax.barh(y,en,color=col,height=.78);ax.barh(y,tr,left=en,color=G,height=.78,edgecolor='white',lw=.8);ax.barh(y,m-en-tr,left=en+tr,color=col,alpha=.5,height=.78,edgecolor='white',lw=.8);ax.text(m+.25,y,'%.1f'%m,va='center',fontsize=7.5,color='#333');y+=1
    T.append(y-1.5);L.append(NF[c]+', '+('lossless' if e=='0' else 'error '+e));y+=.55
    if e=='5':y+=.5
ax.set_yticks(T,L);ax.invert_yaxis();ax.grid(axis='y',visible=False);ax.set_xlabel('Mean latency at 1 Gbit/s (ms)')
from matplotlib.patches import Patch as Q
ax.legend(handles=[Q(color=B,label='VLL encode'),Q(color=B,alpha=.5,label='VLL decode'),Q(color=O,label='x264 encode'),Q(color=O,alpha=.5,label='x264 decode'),Q(color=G,label='link and queue')],fontsize=7.5,frameon=False,loc='lower right')
fig.tight_layout();[fig.savefig('figures/fig1_latency.'+x,dpi=200) for x in('pdf','png')]
sys.path.insert(0,'code');g=[60,80,100,125,150,180,220,270,330,400,500,650,800,1000,1500,2500,5000,10000]
import json,os
fig,ax=plt.subplots(1,2,figsize=(6.6,2.7),sharey=True);D=json.load(open('results/frames.json'))
def lat(by,e,d,g):
    fe=fl=fd=0;s=0
    for i,(b,x,y) in enumerate(zip(by,e,d)):t=i*1001/60;fe=max(fe,t)+x;fl=max(fl,fe)+b*8/g/1000;fd=max(fd,fl)+y;s+=fd-t
    return s/len(by)
for a,(e,t) in zip(ax,(('0','City, lossless'),('5','City, equal quality (41 dB)'))):
    for nm,col in(('VLL',B),('x264',O)):
        q=[lat(*D[nm+e],x) for x in g];a.plot(g,q,color=col,lw=2,marker='o',ms=3.5);a.annotate(nm+(' ultrafast' if nm=='x264' else ''),(g[-1],q[-1]),xytext=(0,-12 if nm=='VLL' else 9),textcoords='offset points',ha='right',color='#333',fontsize=8.5)
        if e=='5':print(nm,[(x,round(v,1)) for x,v in zip(g,q)])
    a.set_xscale('log');a.set_ylim(0,45);a.set_title(t,fontsize=9.5,loc='left');a.set_xlabel('Link rate (Mbit/s)');a.set_xticks([100,300,1000,3000,10000],['100','300','1000','3000','10000']);a.minorticks_off()
ax[0].set_ylabel('Mean latency (ms)');fig.tight_layout();[fig.savefig('figures/fig2_link_rate.'+x,dpi=200) for x in('pdf','png')]
