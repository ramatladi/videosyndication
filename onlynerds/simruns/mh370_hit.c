// Lattice airframe meeting water: nodes joined by bonds that snap beyond a set stretch; water pushes on the skin (1/2 rho v^2 on the
// wetted face, light friction along it; a torn panel catches water from every side). in: n nb | x[3n] nrm[3n] area[n] mass[n] | bond i j L0 k strain ; out: frames of x, bond break time
// squeezed bonds fail at half the stretch, because thin skin buckles
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
#define TEAR 0.06  // torn pieces follow each other into water that is already moving
int main(int c,char**a){FILE*f=fopen(a[1],"rb");int n,nb;float pr[4];fread(&n,4,1,f);fread(&nb,4,1,f);fread(pr,4,4,f);double T=pr[0],dt=pr[1];int nf=(int)pr[2];
 #define A(m) (double*)calloc((m),8)
 float*b=malloc(4*(size_t)(n*11+nb*3)+16);double*x=A(3*n),*v=A(3*n),*N=A(3*n),*F=A(3*n),*ar=A(n),*ms=A(n),*L=A(nb),*k=A(nb),*s=A(nb),*tb=A(nb),*dg=A(n),*nn=A(n);int*I=malloc(8*(size_t)nb);
 fread(b,4,n*11,f);for(int i=0;i<n;i++){for(int j=0;j<3;j++){x[3*i+j]=b[i*11+j];v[3*i+j]=b[i*11+3+j];N[3*i+j]=b[i*11+6+j];}ar[i]=b[i*11+9];ms[i]=b[i*11+10];}
 fread(I,4,2*nb,f);fread(b,4,3*nb,f);for(int i=0;i<nb;i++){L[i]=b[3*i];k[i]=b[3*i+1];s[i]=b[3*i+2];tb[i]=-1;nn[I[2*i]]++;nn[I[2*i+1]]++;}fclose(f);
 FILE*o=fopen(a[2],"wb");long S=(long)(T/dt),ev=S/nf;float*q=malloc(12*n);
 for(long t=0;t<=S;t++){if(t%ev==0){for(int i=0;i<3*n;i++)q[i]=x[i];fwrite(q,4,3*n,o);}
  memset(F,0,24*n);
  for(int e=0;e<nb;e++){if(tb[e]>=0)continue;int i=I[2*e]*3,j=I[2*e+1]*3;double d0=x[j]-x[i],d1=x[j+1]-x[i+1],d2=x[j+2]-x[i+2],l=sqrt(d0*d0+d1*d1+d2*d2)+1e-9,st=l/L[e]-1;
   if(st>s[e]||st<-.5*s[e]){tb[e]=t*dt;dg[I[2*e]]++;dg[I[2*e+1]]++;continue;}
   double w0=v[j]-v[i],w1=v[j+1]-v[i+1],w2=v[j+2]-v[i+2],vr=(w0*d0+w1*d1+w2*d2)/l,g=(k[e]*(l-L[e])+.12*sqrt(k[e]*ms[I[2*e]])*vr)/l;
   F[i]+=g*d0;F[i+1]+=g*d1;F[i+2]+=g*d2;F[j]-=g*d0;F[j+1]-=g*d1;F[j+2]-=g*d2;}
  for(int i=0;i<n;i++){double*X=x+3*i,*V=v+3*i,*G=F+3*i,m=ms[i];if(X[2]<0){double sp=sqrt(V[0]*V[0]+V[1]*V[1]+V[2]*V[2])+1e-9,vn=V[0]*N[3*i]+V[1]*N[3*i+1]+V[2]*N[3*i+2];double wet=X[2]<-.3?1:-X[2]/.3;
     double p=512*ar[i]*vn*fabs(vn)*wet,fr=512*.012*ar[i]*sp*wet;double tear=2.5*dg[i]/(nn[i]+1);if(tear>1)tear=1;fr+=512*TEAR*ar[i]*sp*wet*tear;double lim=.45*m*fabs(vn)/dt;if(fabs(p)>lim)p=p>0?lim:-lim;  // never more than the water can take in one step
     for(int j=0;j<3;j++)G[j]-=p*N[3*i+j]+fr*V[j];G[2]+=m*9.81*1.02*wet; }
   G[2]-=m*9.81;for(int j=0;j<3;j++){V[j]+=dt*G[j]/m;X[j]+=dt*V[j];}}}
 fclose(o);o=fopen(a[3],"wb");for(int e=0;e<nb;e++){float z=tb[e];fwrite(&z,4,1,o);}fclose(o);return 0;}
