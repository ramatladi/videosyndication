// Fast raster layers for Only Nerds (sims.py): glowing particles, ray-traced planets and height fields at 4K.
#include <math.h>
#include <stdint.h>
#include <string.h>
#include <stdlib.h>
#include <omp.h>
typedef float F; typedef uint8_t U8;
static inline F cl(F x,F a,F b){return x<a?a:x>b?b:x;}
void acc_clear(F*a,int W,int H){
 #pragma omp parallel for
 for(int y=0;y<H;y++)memset(a+(size_t)y*W*3,0,sizeof(F)*W*3);}
// additive soft discs: xy px, r px (falls to 0 at r), rgb linear light
void acc_splat(F*a,int W,int H,int n,const F*x,const F*y,const F*r,const F*c){
 #pragma omp parallel
 {int T=omp_get_num_threads(),t=omp_get_thread_num();int Y0=(int64_t)H*t/T,Y1=(int64_t)H*(t+1)/T;
 for(int i=0;i<n;i++){F R=r[i];if(!(R>0))continue;F X=x[i],Y=y[i];if(!(Y+R>=Y0&&Y-R<Y1&&X+R>=0&&X-R<W))continue;
  int x0=X-R<0?0:(int)ceilf(X-R),x1=X+R>W-1?W-1:(int)(X+R),y0=Y-R<Y0?Y0:(int)ceilf(Y-R),y1=Y+R>Y1-1?Y1-1:(int)(Y+R);F q=1/(R*R),cr=c[3*i],cg=c[3*i+1],cb=c[3*i+2];
  for(int v=y0;v<=y1;v++){F dy=v-Y;F*p=a+((size_t)v*W+x0)*3;for(int u=x0;u<=x1;u++,p+=3){F d=1-((u-X)*(u-X)+dy*dy)*q;if(d>0){d*=d;p[0]+=cr*d;p[1]+=cg*d;p[2]+=cb*d;}}}}}}
// screen the light onto a BGRA frame
void acc_blend(const F*a,U8*o,int W,int H,int stride,F k){
 static U8 L[4097];for(int i=0;i<=4096;i++)L[i]=(U8)(255*(1-expf(-i/512.f))+.5f);
 #pragma omp parallel for
 for(int y=0;y<H;y++){const F*p=a+(size_t)y*W*3;U8*q=o+(size_t)y*stride;for(int x=0;x<W;x++,p+=3,q+=4){if(p[0]+p[1]+p[2]<.002f)continue;for(int c=0;c<3;c++){F v=p[c]*k*512;int l=L[v>4096?4096:(int)v];int d=q[2-c];q[2-c]=d+((255-d)*l+127)/255;}}}}
static inline void tex(const U8*t,int tw,int th,F u,F v,F*o){F x=u*tw-.5f,y=v*th-.5f;int i=(int)floorf(x),j=(int)floorf(y);F a=x-i,b=y-j;i=(i%tw+tw)%tw;int i1=(i+1)%tw;j=j<0?0:j>th-1?th-1:j;int j1=j+1>th-1?th-1:j+1;
 const U8*A=t+(j*tw+i)*3,*B=t+(j*tw+i1)*3,*C=t+(j1*tw+i)*3,*D=t+(j1*tw+i1)*3;for(int c=0;c<3;c++)o[c]=((A[c]*(1-a)+B[c]*a)*(1-b)+(C[c]*(1-a)+D[c]*a)*b)/255;}
// ray-traced textured sphere over a BGRA frame. cam: pos[3], R[9] (right, up, fwd); body rotation B[9] (world -> body, y = north).
// mode 0 planet (sun light + ambient), 1 self-lit star (limb darkening), spots: ns x (unit xyz, cos of radius)
void sphere(U8*o,int W,int H,int stride,const F*cam,const F*R,F f,F cx,F cy,const F*C,F rad,const F*B,const U8*t,int tw,int th,const F*L,F amb,const F*rim,F rimk,F alpha,int mode,int ns,const F*sp){
 F d[3]={C[0]-cam[0],C[1]-cam[1],C[2]-cam[2]};F zc=d[0]*R[6]+d[1]*R[7]+d[2]*R[8];if(zc<=rad)return;F xc=d[0]*R[0]+d[1]*R[1]+d[2]*R[2],yc=d[0]*R[3]+d[1]*R[4]+d[2]*R[5];
 F px=cx+f*xc/zc,py=cy-f*yc/zc,pr=f*rad/sqrtf(fmaxf(zc*zc-rad*rad,1e-6f))*1.06f,halo=pr*1.16f;int y0=(int)cl(py-halo,0,H-1),y1=(int)cl(py+halo,0,H-1),x0=(int)cl(px-halo,0,W-1),x1=(int)cl(px+halo,0,W-1);F dd=d[0]*d[0]+d[1]*d[1]+d[2]*d[2];
 F aa=zc/(f*rad); // one pixel in units of the radius
 #pragma omp parallel for schedule(dynamic,16)
 for(int y=y0;y<=y1;y++){U8*q=o+(size_t)y*stride+x0*4;for(int x=x0;x<=x1;x++,q+=4){F a=(x+.5f-cx)/f,b=(cy-y-.5f)/f,v[3],n2=0;for(int k=0;k<3;k++){v[k]=a*R[k]+b*R[3+k]+R[6+k];n2+=v[k]*v[k];}n2=1/sqrtf(n2);for(int k=0;k<3;k++)v[k]*=n2;
  F tb=v[0]*d[0]+v[1]*d[1]+v[2]*d[2];F m=sqrtf(fmaxf(dd-tb*tb,0))/rad;F c[3],A;
  if(m<1){F h=sqrtf(fmaxf(rad*rad*(1-m*m),0));F s=tb-h,N[3];for(int k=0;k<3;k++)N[k]=(v[k]*s-d[k])/rad;F mu=-(N[0]*v[0]+N[1]*v[1]+N[2]*v[2]);
   F e[3];for(int k=0;k<3;k++)e[k]=B[3*k]*N[0]+B[3*k+1]*N[1]+B[3*k+2]*N[2];F la=asinf(cl(e[1],-1,1)),lo=atan2f(e[0],e[2]);tex(t,tw,th,lo*.15915494f+.5f,.5f-la*.31830989f,c);
   if(mode==1){F g=.35f+.65f*sqrtf(fmaxf(mu,0));for(int i=0;i<ns;i++){F w=e[0]*sp[4*i]+e[1]*sp[4*i+1]+e[2]*sp[4*i+2],cr=sp[4*i+3];if(w>cr){F u=(1-w)/(1-cr);g*=u<.3f?.1f:u<.36f?.1f+(u-.3f)*7:u<.92f?.52f:.52f+(u-.92f)*6;}}for(int k=0;k<3;k++)c[k]*=g;}
   else{F l=N[0]*L[0]+N[1]*L[1]+N[2]*L[2];l=cl(l*1.05f+.02f,0,1);F s_=amb+(1-amb)*l;F fr=powf(1-cl(mu,0,1),3)*rimk*(.25f+.75f*l);for(int k=0;k<3;k++)c[k]=cl(c[k]*s_+rim[k]*fr,0,1);}
   A=alpha*cl((1-m)/aa,0,1);if(m>1-aa*1.5f){} }
  else{F g=(m-1)/.15f;if(g>1||rimk<=0)continue;g=(1-g);g=g*g*g*.55f*rimk;F l=1;if(mode==0){F N[3];for(int k=0;k<3;k++)N[k]=(v[k]*tb-d[k])/rad;l=cl(N[0]*L[0]+N[1]*L[1]+N[2]*L[2]+.35f,0,1);}for(int k=0;k<3;k++)c[k]=rim[k];A=alpha*g*l;}
  for(int k=0;k<3;k++)q[2-k]=(U8)(q[2-k]*(1-A)+255*c[k]*A+.5f);}}}
// smooth filled rectangle fade: darken a band (used behind the end card)
void dim(U8*o,int W,int H,int stride,F k){int q=(int)(256*k);
 #pragma omp parallel for
 for(int y=0;y<H;y++){U8*p=o+(size_t)y*stride;for(int x=0;x<W*4;x++)p[x]=(p[x]*q)>>8;}}
// opaque shaded balls, already sorted far to near; L = light in camera axes (right, up, forward)
void balls(U8*o,int W,int H,int stride,int n,const F*x,const F*y,const F*r,const F*c,const F*L,F amb){
 #pragma omp parallel
 {int T=omp_get_num_threads()*4;
 #pragma omp for schedule(dynamic,1)
 for(int t=0;t<T;t++){int Y0=(int64_t)H*t/T,Y1=(int64_t)H*(t+1)/T;
 for(int i=0;i<n;i++){F R=r[i],X=x[i],Y=y[i];if(!(R>.3f)||!(Y+R+1>=Y0&&Y-R-1<Y1&&X+R+1>=0&&X-R-1<W))continue;int x0=(int)cl(X-R-1,0,W-1),x1=(int)cl(X+R+1,0,W-1),y0=(int)cl(Y-R-1,Y0,Y1-1),y1=(int)cl(Y+R+1,Y0,Y1-1);
  for(int v=y0;v<=y1;v++){U8*q=o+(size_t)v*stride+x0*4;F b=(Y-v)/R;for(int u=x0;u<=x1;u++,q+=4){F a=(u-X)/R,m=a*a+b*b;F e=(1-sqrtf(m))*R+.5f;if(e<=0)continue;if(e>1)e=1;F z=sqrtf(fmaxf(1-m,0));F l=a*L[0]+b*L[1]-z*L[2];l=l<0?0:l;F s=amb+(1-amb)*l,h=l>.93f?(l-.93f)*4:0;
   for(int k=0;k<3;k++){F w=c[3*i+k]*s+h;w=w>1?1:w;q[2-k]=(U8)(q[2-k]*(1-e)+255*w*e+.5f);}}}}}}}
