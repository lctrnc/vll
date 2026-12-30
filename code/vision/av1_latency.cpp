// AV1 (libaom) tiempo real, sin retardo. uso: aoml f W H cq(0=sin perdida) cpu pantalla(0/1) salida
#include <aom/aom_encoder.h>
#include <aom/aom_decoder.h>
#include <aom/aomcx.h>
#include <aom/aomdx.h>
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <vector>
using namespace std;using C=chrono::steady_clock;auto ms=[](auto a,auto b){return chrono::duration<double,milli>(b-a).count();};
#define X(e) if((e)!=AOM_CODEC_OK){fprintf(stderr,"fallo %s\n",#e);return 2;}
int main(int c,char**v){int W=atoi(v[2]),H=atoi(v[3]),q=atoi(v[4]),cpu=atoi(v[5]),sc=atoi(v[6]);FILE*f=fopen(v[1],"rb"),*o=c>7?fopen(v[7],"wb"):0;
 aom_codec_enc_cfg_t g;X(aom_codec_enc_config_default(aom_codec_av1_cx(),&g,AOM_USAGE_REALTIME));
 g.g_w=W;g.g_h=H;g.g_timebase={1001,60000};g.g_threads=2;g.g_lag_in_frames=0;g.rc_end_usage=AOM_Q;g.kf_max_dist=60;g.kf_min_dist=0;g.rc_min_quantizer=0;g.rc_max_quantizer=q?63:0;
 aom_codec_ctx_t e,d;X(aom_codec_enc_init(&e,aom_codec_av1_cx(),&g,0));
 X(aom_codec_control(&e,AOME_SET_CPUUSED,cpu));X(aom_codec_control(&e,AOME_SET_CQ_LEVEL,q));X(aom_codec_control(&e,AV1E_SET_TILE_COLUMNS,1));X(aom_codec_control(&e,AV1E_SET_ROW_MT,1));
 if(!q)X(aom_codec_control(&e,AV1E_SET_LOSSLESS,1));
 if(sc){X(aom_codec_control(&e,AV1E_SET_TUNE_CONTENT,AOM_CONTENT_SCREEN));X(aom_codec_control(&e,AV1E_SET_ENABLE_PALETTE,1));X(aom_codec_control(&e,AV1E_SET_ENABLE_INTRABC,1));}
 aom_codec_dec_cfg_t dc{2,0,0,1};X(aom_codec_dec_init(&d,aom_codec_av1_dx(),&dc,0));
 aom_image_t im;aom_img_alloc(&im,AOM_IMG_FMT_I420,W,H,32);vector<unsigned char>a(W*H*3/2);puts("frame,bytes,enc_ms,dec_ms,sse_y,maxerr");
 for(int i=0;fread(a.data(),1,a.size(),f)==a.size();i++){
  auto t0=C::now();size_t p=0;for(int k=0;k<3;k++)for(int y=0;y<(k?H/2:H);y++){int w=k?W/2:W;copy(&a[p],&a[p]+w,im.planes[k]+y*im.stride[k]);p+=w;}
  X(aom_codec_encode(&e,&im,i,1,0));vector<unsigned char>b;aom_codec_iter_t it=0;while(auto*k=aom_codec_get_cx_data(&e,&it))if(k->kind==AOM_CODEC_CX_FRAME_PKT)b.insert(b.end(),(unsigned char*)k->data.frame.buf,(unsigned char*)k->data.frame.buf+k->data.frame.sz);
  auto t1=C::now();X(aom_codec_decode(&d,b.data(),b.size(),0));it=0;auto*r=aom_codec_get_frame(&d,&it);auto t2=C::now();if(!r)return 3;
  double s=0;int m=0;p=0;for(int k=0;k<3;k++)for(int y=0;y<(k?H/2:H);y++){int w=k?W/2:W;auto*l=r->planes[k]+y*r->stride[k];for(int x=0;x<w;x++){int z=abs(l[x]-a[p++]);m=max(m,z);if(!k)s+=z*z;}if(o)fwrite(l,1,w,o);}
  printf("%d,%zu,%f,%f,%f,%d\n",i,b.size(),ms(t0,t1),ms(t1,t2),s,m);}
}
