#include <cstdint>
extern "C"{
#include <x264.h>
#include <libavcodec/avcodec.h>
}
#include <chrono>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <vector>
#include <cmath>
using namespace std;using C=chrono::steady_clock;double ms(C::time_point a,C::time_point b){return chrono::duration<double,milli>(b-a).count();}
int main(int c,char**v){int W=atoi(v[2]),H=atoi(v[3]);double q=atof(v[4]);int th=atoi(v[5]);const char*pr=v[6];FILE*o=c>7?fopen(v[7],"wb"):0;FILE*f=fopen(v[1],"rb");int F=W*H*3/2;vector<unsigned char>b(F);
 x264_param_t p;x264_param_default_preset(&p,pr,"zerolatency");p.i_width=W;p.i_height=H;p.i_csp=X264_CSP_I420;p.i_fps_num=60000;p.i_fps_den=1001;p.i_threads=th;p.i_keyint_max=60;p.i_log_level=X264_LOG_ERROR;p.b_repeat_headers=1;p.b_annexb=1;
 if(q==0){p.rc.i_rc_method=X264_RC_CQP;p.rc.i_qp_constant=0;}else{p.rc.i_rc_method=X264_RC_CRF;p.rc.f_rf_constant=q;x264_param_apply_profile(&p,"high");}
 x264_t*e=x264_encoder_open(&p);const AVCodec*dc=avcodec_find_decoder(AV_CODEC_ID_H264);auto*d=avcodec_alloc_context3(dc);d->thread_count=th;d->thread_type=FF_THREAD_SLICE;d->flags|=AV_CODEC_FLAG_LOW_DELAY;avcodec_open2(d,dc,0);auto*fr=av_frame_alloc();auto*pk=av_packet_alloc();
 x264_picture_t in,out;x264_picture_init(&in);in.img.i_csp=X264_CSP_I420;in.img.i_plane=3;in.img.plane[0]=b.data();in.img.plane[1]=b.data()+W*H;in.img.plane[2]=b.data()+W*H*5/4;in.img.i_stride[0]=W;in.img.i_stride[1]=in.img.i_stride[2]=W/2;int i=0;puts("frame,bytes,enc,dec,sse,max");
 while(fread(b.data(),1,F,f)==(size_t)F){in.i_pts=i;x264_nal_t*n;int nn;auto t0=C::now();int z=x264_encoder_encode(e,&n,&nn,&in,&out);auto t1=C::now();vector<unsigned char>s(n[0].p_payload,n[0].p_payload+z);s.resize(z+64);pk->data=s.data();pk->size=z;auto t2=C::now();avcodec_send_packet(d,pk);int r=avcodec_receive_frame(d,fr);auto t3=C::now();if(r){puts("SIN CUADRO");return 1;}
  if(o)for(int k=0;k<3;k++)for(int y=0;y<(k?H/2:H);y++)fwrite(fr->data[k]+y*fr->linesize[k],1,k?W/2:W,o);
  double ss=0;int mx=0;for(int k=0;k<3;k++){int w=k?W/2:W,h=k?H/2:H;auto*a=in.img.plane[k];for(int y=0;y<h;y++)for(int x=0;x<w;x++){int g=a[y*w+x]-fr->data[k][y*fr->linesize[k]+x];mx=max(mx,abs(g));if(!k)ss+=g*g;}}printf("%d,%d,%.3f,%.3f,%.0f,%d\n",i++,z,ms(t0,t1),ms(t2,t3),ss,mx);}}
