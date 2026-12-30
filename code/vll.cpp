// VLL video codec, reference benchmark. Andres Sebastian Pirolo, 2026. PolyForm Noncommercial 1.0.0.
// Build: g++ -O3 -march=native -std=c++17 vll.cpp -o vll -lzstd -pthread
// Run:   ./vll input.yuv W H lambda K strips mode [decoded.yuv]
// Paper configuration: K=60, strips=4, mode=6 (horizontal key predictor + sparse mask).
// mode bits, 1: midpoint correction (not used in the paper). 2: horizontal key predictor. 4: sparse mask. 8: no motion.
#include <algorithm>
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <cmath>
#include <vector>
#include <thread>
#include <fstream>
#include <zstd.h>
using namespace std;
using Byte=unsigned char;
using Buf=vector<Byte>;
using Clock=chrono::steady_clock;
struct Plane {int off,w,h,rows,y0;};
struct Vec {int dx=0,dy=0;};
// Sampled translation search. Use zero motion for quiet regions.
Vec searchMV(const Byte* a,const Byte* b,Plane p,int lam,Vec seed,bool chroma){
 if(p.w<24 || p.h<24) return {};
 auto cost=[&](int dx,int dy){
   int sum=0;
   for(int y=8;y<p.h-8;y+=13)
    for(int x=8;x<p.w-8;x+=19){
     int i=p.off+y*p.w+x;
     sum+=max(0,abs(a[i]-b[i+dy*p.w+dx])-lam);
    }
   return sum;
 };
 Vec best;
 int score=cost(0,0);
 if(!score) return best;
 auto test=[&](int x,int y){
   int v=cost(x,y);
   if(v<score){score=v;best={x,y};}
 };
 if(chroma){
   test(seed.dx/2,seed.dy/2);
   if(score) for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++)
     test(seed.dx/2+x,seed.dy/2+y);
 }else{
   for(int y=-8;y<=8;y+=2)for(int x=-8;x<=8;x+=2)test(x,y);
   Vec c=best;
   for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++)
    if(abs(c.dx+x)<=8 && abs(c.dy+y)<=8)test(c.dx+x,c.dy+y);
 }
 return best;
}
void predict(const Byte* old, Byte* dst,Plane p,Vec v){
 int lo=max(0,-v.dx),hi=p.w-max(0,v.dx);
 for(int y=0;y<p.h;y++){
  auto src=old+p.off+(clamp(y+p.y0+v.dy,0,p.rows-1)-p.y0)*p.w;
  auto row=dst+p.off+y*p.w;
  memset(row,src[0],lo);
  memcpy(row+lo,src+(lo+v.dx),hi-lo);
  memset(row+hi,src[p.w-1],p.w-hi);
 }
}
// One modulo byte per residual, no sentinel. Optional split bitmap.
void encode(const Byte* cur,const Byte* old,Byte* rec,Plane* planes,
            bool key,int lam,int mode,Buf& pkt){
 Buf p;
 p.reserve(planes[0].w*planes[0].h*2+64);
 p.push_back(key?1:0);
 Vec seed;
 for(int k=0;k<3;k++){
  Plane pl=planes[k];
  int n=pl.w*pl.h;
  auto a=cur+pl.off;
  auto d=rec+pl.off;
  if(key){
   memcpy(d,a,n);
   auto start=p.size();p.resize(start+n);
   auto out=p.data()+start;
   if(mode&2){
    for(int i=0;i<n;i+=pl.w){
     out[i]=a[i];
     for(int x=i+1;x<i+pl.w;x++)out[x]=a[x]-a[x-1];
    }
   }else memcpy(out,a,n);
   continue;
  }
  Vec v=(mode&8)?Vec{}:searchMV(cur,old,pl,lam,seed,k!=0);
  if(!k) seed=v;
  p.push_back(v.dx+8);p.push_back(v.dy+8);
  predict(old,rec,pl,v);
  auto pos=p.size();
  p.resize(pos+n);
  auto r=p.data()+pos;
  for(int i=0;i<n;i++){
   int diff=a[i]-d[i],step=0;
   if(abs(diff)>lam){
    step=diff;
    if(mode&1)step-=clamp(diff/2,-lam,lam);
   }
   d[i]+=step;r[i]=step;
  }
  if(mode&4){
   Buf sparse((n+7)/8);
   for(int i=0;i<n;i++)if(r[i]){
    sparse[i/8]|=1u<<(i%8);
    sparse.push_back(r[i]);
   }
   p.resize(pos);p.insert(p.end(),sparse.begin(),sparse.end());
  }
 }
 pkt.resize(ZSTD_compressBound(p.size()));
 size_t z=ZSTD_compress(pkt.data(),pkt.size(),p.data(),p.size(),1);
 if(ZSTD_isError(z))abort();
 pkt.resize(z);
}
// Trusted in-memory benchmark only. Dimensions and mode negotiated out of band.
void decode(const Buf& pkt,const Byte* old,Byte* dec,Plane* planes,int mode){
 auto raw=ZSTD_getFrameContentSize(pkt.data(),pkt.size());
 if(raw<1||raw>size_t(planes[0].w)*planes[0].h*2+64)abort();
 Buf p(raw);
 if(ZSTD_decompress(p.data(),raw,pkt.data(),pkt.size())!=raw)abort();
 size_t pos=1;
 for(int k=0;k<3;k++){
  auto pl=planes[k];int n=pl.w*pl.h;
  auto d=dec+pl.off;
  if(p[0]){
   if(pos+n>raw)abort();
   memcpy(d,p.data()+pos,n);pos+=n;
   if(mode&2)for(int i=0;i<n;i+=pl.w)
    for(int j=i+1;j<i+pl.w;j++)d[j]+=d[j-1];
   continue;
  }
  if(pos+2>raw)abort();
  Vec v{p[pos]-8,p[pos+1]-8};pos+=2;
  if(abs(v.dx)>8||abs(v.dy)>8||abs(v.dx)>pl.w)abort();
  predict(old,dec,pl,v);
  if(mode&4){
   auto mask=p.data()+pos;
   pos+=(n+7)/8;
   if(pos>raw)abort();
   for(int i=0;i<n;i+=8){
    unsigned bits=mask[i/8];
    while(bits){
     int j=i+__builtin_ctz(bits);
     if(j>=n||pos>=raw)abort();
     d[j]+=p[pos++];bits&=bits-1;
    }
   }
  }else{
   if(pos+n>raw)abort();
   for(int i=0;i<n;i++)d[i]+=p[pos+i];
   pos+=n;
  }
 }
 if(pos!=raw)abort();
}
int main(int argc,char**argv){
 if(argc<8)return 1;
 int w=atoi(argv[2]),h=atoi(argv[3]),lam=atoi(argv[4]),K=atoi(argv[5]),T=atoi(argv[6]),mode=atoi(argv[7]);
 if(w<2||w>8192||h<2||h>8192||w%2||h%2||lam<0||lam>255||K<1||T<1||T>min(h/2,64)||mode<0||mode>15)return 1;
 int L=w*h,F=L+L/2;
 Buf a(F),rec(F),ref(F),dec(F),prev(F);
 ifstream in(argv[1],ios::binary);
 ofstream out;if(argc>8)out.open(argv[8],ios::binary);
 vector<Buf> packets(T);
 vector<Plane> tile(T*3);
 for(int t=0;t<T;t++){
  int y=h/2*t/T,dy=h/2*(t+1)/T-y;
  tile[3*t]={2*y*w,w,2*dy,h,2*y};
  for(int k=1;k<=2;k++)tile[3*t+k]={L+(k-1)*L/4+y*w/2,w/2,dy,h/2,y};
 }
 auto run=[&](auto fn){
  vector<thread> th;
  for(int t=1;t<T;t++)th.emplace_back(fn,t);
  fn(0);for(auto& x:th)x.join();
 };
 int i=0;
 puts("frame,key,bytes,enc_ms,dec_ms,sse_y,maxerr");
 while(in.read((char*)a.data(),F)){
  bool key=i%K==0;
  auto start=Clock::now();
  ref.swap(rec);
  run([&](int t){encode(a.data(),ref.data(),rec.data(),&tile[3*t],key,lam,mode,packets[t]);});
  auto mid=Clock::now();
  prev.swap(dec);
  run([&](int t){decode(packets[t],prev.data(),dec.data(),&tile[3*t],mode);});
  auto end=Clock::now();
  if(rec!=dec)return 2;
  long long se=0;int mx=0;
  for(int j=0;j<F;j++){
   int e=a[j]-dec[j];mx=max(mx,abs(e));if(j<L)se+=e*e;
  }
  if(mx>lam)return 3;
  size_t bytes=0;for(auto& p:packets)bytes+=p.size()+4;
  printf("%d,%d,%zu,%.6f,%.6f,%lld,%d\n",i,key,bytes,chrono::duration<double,milli>(mid-start).count(),chrono::duration<double,milli>(end-mid).count(),se,mx);
  if(argc>8 && !out.write((char*)dec.data(),F))return 4;
  i++;
 }
 return i&&in.eof()&&!in.gcount()?0:5;
}
