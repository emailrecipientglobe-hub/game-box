// distance shapes, blending, surface detail and light baking for the sculpting tool
#include <math.h>
#include <string.h>
#include <stdlib.h>
typedef struct{int t,op,g,bone;float c[3],m[9],d[8],k,col[3],soft,em;}P; // op 0 add 1 cut 2 paint 3 keep-inside
typedef struct{int a,b,tex;float amp,frq,cm,rough,metal,ao;}G;
static inline float cl(float x,float a,float b){return x<a?a:x>b?b:x;}
static inline float mx(float a,float b){return a>b?a:b;} static inline float mn(float a,float b){return a<b?a:b;}
static unsigned hs(int x,int y,int z){unsigned h=(unsigned)x*374761393u+(unsigned)y*668265263u+(unsigned)z*2147483647u;h=(h^(h>>13))*1274126177u;return h^(h>>16);}
static float vn(float x,float y,float z){int i=(int)floorf(x),j=(int)floorf(y),k=(int)floorf(z);float f=x-i,g=y-j,h=z-k;f=f*f*(3-2*f);g=g*g*(3-2*g);h=h*h*(3-2*h);
#define H(a,b,c) ((hs(i+a,j+b,k+c)&65535)/65535.f)
 float a=H(0,0,0)+(H(1,0,0)-H(0,0,0))*f,b=H(0,1,0)+(H(1,1,0)-H(0,1,0))*f,c=H(0,0,1)+(H(1,0,1)-H(0,0,1))*f,d=H(0,1,1)+(H(1,1,1)-H(0,1,1))*f;a+=(b-a)*g;c+=(d-c)*g;return a+(c-a)*h;}
static float fbm(float x,float y,float z,int o){float s=0,a=.5,n=0;for(int i=0;i<o;i++){s+=a*vn(x,y,z);n+=a;a*=.5;x=x*2.03f+7.1f;y=y*2.03f+3.7f;z=z*2.03f+1.3f;}return s/n;}
static float height(int t,const float*p,float f){float x=p[0]*f,y=p[1]*f,z=p[2]*f;switch(t){
 case 1:{float w=fbm(x*.13f,y*.13f,z*.13f,2)*3;float a=vn(x+w,y+w,z*.22f),b=vn(x*2.1f-w,y*2.1f,z*.4f+9);return a*.6f+b*.4f-.5f;} // fur
 case 2:{float w=fbm(x*.045f,y*.045f,z*.07f,3);float r=1-fabsf(2*fbm(x*.07f+w*2,y*.07f,z*.05f+w,2)-1);float v=sinf(x*1.9f+y*1.9f)*sinf(z*1.9f);return (r-.7f)*.9f+v*.07f;} // cloth: soft folds and a weave
 case 3:{float w=fbm(x*.25f,y*.25f,z*.05f,3);float r=sinf((w*9+x*.35f+y*.2f)*3.2f);return r*.33f+vn(x*2.3f,y*2.3f,z*.12f)*.5f-.25f;} // wood along z
 case 4:return fbm(x*.5f,y*.5f,z*.5f,4)-.5f; // clay, skin, stone
 case 5:{float a=atan2f(y,x)*f*.42f,b=z*1.05f,q=a-floorf(a)-.5f;float v=sinf((b+fabsf(q)*1.1f)*6.283f)*.5f;return (v*.5f+.25f-fabsf(q)*.9f)*.8f;} // knitting
 case 6:{float bd=9,b2=9;int I=floorf(x),J=floorf(y),L=floorf(z);for(int a=-1;a<2;a++)for(int b=-1;b<2;b++)for(int c=-1;c<2;c++){unsigned h=hs(I+a,J+b,L+c);float X=I+a+(h&255)/255.f-x,Y=J+b+((h>>8)&255)/255.f-y,Z=L+c+((h>>16)&255)/255.f-z,d=X*X+Y*Y+Z*Z;if(d<bd){b2=bd;bd=d;}else if(d<b2)b2=d;}return cl((sqrtf(b2)-sqrtf(bd))*1.6f,0,1)-.5f;} // scales, pebbles
 case 7:return (vn(x*3,y*3,z*.15f)-.5f)*.5f+(fbm(x*.2f,y*.2f,z*.2f,3)-.5f)*.6f; // metal
 case 8:{float w=vn(x*.2f,y*.2f,z*.2f);float s=sinf(x*.5f+w*2)*sinf(y*.5f)*sinf(z*.5f+w);return s*.5f;}}
 return 0;}
static float sd(const P*q,const float*w){float r[3]={w[0]-q->c[0],w[1]-q->c[1],w[2]-q->c[2]},p[3];const float*m=q->m,*d=q->d;p[0]=m[0]*r[0]+m[1]*r[1]+m[2]*r[2];p[1]=m[3]*r[0]+m[4]*r[1]+m[5]*r[2];p[2]=m[6]*r[0]+m[7]*r[1]+m[8]*r[2];
 switch(q->t){
 case 0:{float a=p[0]/d[0],b=p[1]/d[1],c=p[2]/d[2],k0=sqrtf(a*a+b*b+c*c);a/=d[0];b/=d[1];c/=d[2];float k1=sqrtf(a*a+b*b+c*c);return k1<1e-6f?-mn(d[0],mn(d[1],d[2])):k0*(k0-1)/k1;}
 case 1:{float bx=d[0],by=d[1],bz=d[2],l=bx*bx+by*by+bz*bz,t=cl((p[0]*bx+p[1]*by+p[2]*bz)/mx(l,1e-9f),0,1);float x=p[0]-bx*t,y=p[1]-by*t,z=p[2]-bz*t;return sqrtf(x*x+y*y+z*z)-(d[3]+(d[4]-d[3])*t);}
 case 2:{float x=fabsf(p[0])-d[0]+d[3],y=fabsf(p[1])-d[1]+d[3],z=fabsf(p[2])-d[2]+d[3];float X=mx(x,0),Y=mx(y,0),Z=mx(z,0);return sqrtf(X*X+Y*Y+Z*Z)+mn(mx(x,mx(y,z)),0)-d[3];}
 case 3:{float a=sqrtf(p[0]*p[0]+p[1]*p[1])-d[0];return sqrtf(a*a+p[2]*p[2])-d[1];}
 case 4:{float h=d[2],R=d[3],t=cl((p[2]+h)/(2*h),0,1),rr=d[0]+(d[1]-d[0])*t,x=sqrtf(p[0]*p[0]+p[1]*p[1])-rr+R,y=fabsf(p[2])-h+R;float sl=1/sqrtf(1+(d[1]-d[0])*(d[1]-d[0])/(4*h*h));x*=sl;float X=mx(x,0),Y=mx(y,0);return sqrtf(X*X+Y*Y)+mn(mx(x,y),0)-R;}
 case 5:return p[2];
 case 6:{float best=1e9;float A[3]={0,0,0};int N=12;for(int i=1;i<=N;i++){float t=i/(float)N,u=1-t,B[3];for(int j=0;j<3;j++)B[j]=2*u*t*d[j]+t*t*d[3+j];float e[3]={B[0]-A[0],B[1]-A[1],B[2]-A[2]},l=e[0]*e[0]+e[1]*e[1]+e[2]*e[2],s=cl(((p[0]-A[0])*e[0]+(p[1]-A[1])*e[1]+(p[2]-A[2])*e[2])/mx(l,1e-12f),0,1);float x=p[0]-A[0]-e[0]*s,y=p[1]-A[1]-e[1]*s,z=p[2]-A[2]-e[2]*s,tt=(i-1+s)/N,v=sqrtf(x*x+y*y+z*z)-(d[6]+(d[7]-d[6])*tt);if(v<best)best=v;memcpy(A,B,12);}return best;}}
 return 1e9;}
static float dg(const P*ps,const G*g,const float*p){float d=1e9;for(int i=g->a;i<g->b;i++){const P*q=ps+i;if(q->op==2)continue;float e=sd(q,p),k=q->k,h;if(q->op==0){if(d>1e8){d=e;continue;}h=k>0?mx(k-fabsf(d-e),0)/k:0;d=mn(d,e)-h*h*k*.25f;}else{if(q->op==1)e=-e;h=k>0?mx(k-fabsf(d-e),0)/k:0;d=mx(d,e)+h*h*k*.25f;}}return d;}
static float emb(const P*ps,const G*g,const float*p){float s=0;for(int i=g->a;i<g->b;i++)if(ps[i].op==2&&ps[i].em){float e=sd(ps+i,p),t=cl(.5f-e/ps[i].soft,0,1);s+=ps[i].em*t*t*(3-2*t);}return s;}
static float dd(const P*ps,const G*g,const float*p){return dg(ps,g,p)-g->amp*height(g->tex,p,g->frq)-emb(ps,g,p);}
static float all(const P*ps,const G*gs,int n,const float*p){float d=1e9;for(int i=0;i<n;i++){if(gs[i].ao<=0)continue;float e=dg(ps,gs+i,p);if(e<d)d=e;}return d;}
void grid(const P*ps,const G*g,const float*o,float v,int nx,int ny,int nz,float*out){
#pragma omp parallel for schedule(dynamic)
 for(int i=0;i<nx;i++)for(int j=0;j<ny;j++)for(int k=0;k<nz;k++){float p[3]={o[0]+i*v,o[1]+j*v,o[2]+k*v};out[((long)i*ny+j)*nz+k]=dg(ps,g,p)-emb(ps,g,p);}}
void dist_all(const P*ps,const G*gs,int n,int skip,const float*pt,long np,float*out){
#pragma omp parallel for
 for(long i=0;i<np;i++){float d=1e9;for(int j=0;j<n;j++){if(j==skip||gs[j].ao<=0)continue;float e=dg(ps,gs+j,pt+3*i);if(e<d)d=e;}out[i]=d;}}
static void grad(const P*ps,const G*g,const float*p,float e,int disp,float*n){static const float K[4][3]={{1,-1,-1},{-1,-1,1},{-1,1,-1},{1,1,1}};n[0]=n[1]=n[2]=0;for(int i=0;i<4;i++){float q[3]={p[0]+K[i][0]*e,p[1]+K[i][1]*e,p[2]+K[i][2]*e},d=disp?dd(ps,g,q):dg(ps,g,q)-emb(ps,g,q);for(int j=0;j<3;j++)n[j]+=K[i][j]*d;}float l=sqrtf(n[0]*n[0]+n[1]*n[1]+n[2]*n[2])+1e-12f;for(int j=0;j<3;j++)n[j]/=l;}
void project(const P*ps,const G*g,float*pt,long np,float*nr,int it,float mxs){
#pragma omp parallel for
 for(long i=0;i<np;i++){float*p=pt+3*i,n[3];for(int k=0;k<it;k++){grad(ps,g,p,.0015f,0,n);float d=cl(dg(ps,g,p)-emb(ps,g,p),-mxs,mxs);for(int j=0;j<3;j++)p[j]-=n[j]*d;}grad(ps,g,p,.004f,0,n);memcpy(nr+3*i,n,12);}}
void weights(const P*ps,const G*g,const float*pt,long np,int nb,float soft,float*w){
#pragma omp parallel for
 for(long i=0;i<np;i++){float*o=w+i*nb;for(int j=0;j<nb;j++)o[j]=0;float m=1e9;for(int j=g->a;j<g->b;j++)if(ps[j].op==0){float d=sd(ps+j,pt+3*i);if(d<m)m=d;}float s=0;for(int j=g->a;j<g->b;j++)if(ps[j].op==0){float e=expf(-(sd(ps+j,pt+3*i)-m)/soft);o[ps[j].bone]+=e;s+=e;}for(int j=0;j<nb;j++)o[j]/=s;}}
// colour (3), occlusion, roughness, metal, detailed normal (3) for every point
void shade(const P*ps,const G*gs,int ng,int gi,const float*pt,const float*nr,long np,float scale,float eps,float*out){const G*g=gs+gi;
#pragma omp parallel for schedule(dynamic,512)
 for(long i=0;i<np;i++){const float*p=pt+3*i,*n=nr+3*i;float*o=out+9*i,c[3]={0,0,0},s=0,m=1e9;float ds[64];int c0=0;for(int j=g->a;j<g->b&&j-g->a<64;j++)if(ps[j].op==0){ds[j-g->a]=sd(ps+j,p);if(ds[j-g->a]<m)m=ds[j-g->a];}
  for(int j=g->a;j<g->b&&j-g->a<64;j++)if(ps[j].op==0){float e=expf(-(ds[j-g->a]-m)/ps[j].soft);for(int k=0;k<3;k++)c[k]+=e*ps[j].col[k];s+=e;}for(int k=0;k<3;k++)c[k]/=s;
  for(int j=g->a;j<g->b;j++)if(ps[j].op==2&&ps[j].col[0]>=0){float e=cl(.5f-sd(ps+j,p)/ps[j].soft,0,1);e=e*e*(3-2*e);for(int k=0;k<3;k++)c[k]+=(ps[j].col[k]-c[k])*e;}
  float h=height(g->tex,p,g->frq),lf=fbm(p[0]*5/scale,p[1]*5/scale,p[2]*5/scale,3)-.5f;
  float oc=0,w=1;for(int k=1;k<=6;k++){float r=scale*.022f*k*k*.62f,q[3]={p[0]+n[0]*r,p[1]+n[1]*r,p[2]+n[2]*r};float d=all(ps,gs,ng,q);oc+=w*cl((r-d)/r,0,1);w*=.72f;}oc/=1+.72f+.518f+.373f+.268f+.193f;float ao=cl(1-oc*1.35f,0,1);
  float cv=0;{float e=scale*.018f;for(int k=0;k<3;k++){float q[3]={p[0],p[1],p[2]};q[k]+=e;cv+=dg(ps,g,q);q[k]-=2*e;cv+=dg(ps,g,q);}cv=cl(cv/e*.5f,-1,1);}
  float lum=1+g->cm*h*2+lf*.10f+cl(cv,-.4f,.5f)*.12f;lum*=.72f+.28f*ao;for(int k=0;k<3;k++)o[k]=cl(c[k]*lum,0,1);if(ao<1){float r=(1-ao)*.10f;o[0]=cl(o[0]*(1+r),0,1);o[2]=cl(o[2]*(1-r*.4f),0,1);} // creases stay warm
  o[3]=ao;o[4]=cl(g->rough+h*.12f,0.04f,1);o[5]=g->metal;grad(ps,g,p,eps,1,o+6);}}
// which spot in space each dot of the picture belongs to
void raster(const float*uv,const float*pos,const float*nor,const int*idx,const int*grp,int nt,int N,float*op,float*on,float*tb,int*og){for(int f=0;f<nt;f++){const int*I=idx+3*f;const float*a=uv+2*I[0],*b=uv+2*I[1],*c=uv+2*I[2];float ax=a[0]*N,ay=a[1]*N,bx=b[0]*N,by=b[1]*N,cx=c[0]*N,cy=c[1]*N,d=(by-cy)*(ax-cx)+(cx-bx)*(ay-cy);if(fabsf(d)<1e-9f)continue;
  float e1[3],e2[3];for(int j=0;j<3;j++){e1[j]=pos[3*I[1]+j]-pos[3*I[0]+j];e2[j]=pos[3*I[2]+j]-pos[3*I[0]+j];}float u1=b[0]-a[0],v1=b[1]-a[1],u2=c[0]-a[0],v2=c[1]-a[1];float G11=e1[0]*e1[0]+e1[1]*e1[1]+e1[2]*e1[2],G12=e1[0]*e2[0]+e1[1]*e2[1]+e1[2]*e2[2],G22=e2[0]*e2[0]+e2[1]*e2[1]+e2[2]*e2[2],D=G11*G22-G12*G12;if(D<1e-20f)continue;float gu[3],gv[3];for(int j=0;j<3;j++){gu[j]=((G22*u1-G12*u2)*e1[j]+(G11*u2-G12*u1)*e2[j])/D;gv[j]=((G22*v1-G12*v2)*e1[j]+(G11*v2-G12*v1)*e2[j])/D;}
  int x0=mx(0,floorf(mn(ax,mn(bx,cx))-1)),x1=mn(N-1,ceilf(mx(ax,mx(bx,cx))+1)),y0=mx(0,floorf(mn(ay,mn(by,cy))-1)),y1=mn(N-1,ceilf(mx(ay,mx(by,cy))+1));float tol=-1.1f/mx(1,sqrtf(fabsf(d)));for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){float X=x+.5f,Y=y+.5f,u=((by-cy)*(X-cx)+(cx-bx)*(Y-cy))/d,v=((cy-ay)*(X-cx)+(ax-cx)*(Y-cy))/d,w=1-u-v;if(u<tol||v<tol||w<tol)continue;int in=u>=0&&v>=0&&w>=0;long k=(long)y*N+x;if(og[k]>=0&&!in)continue;og[k]=grp[f];for(int j=0;j<3;j++){op[3*k+j]=pos[3*I[0]+j]*u+pos[3*I[1]+j]*v+pos[3*I[2]+j]*w;on[3*k+j]=nor[3*I[0]+j]*u+nor[3*I[1]+j]*v+nor[3*I[2]+j]*w;tb[6*k+j]=gu[j];tb[6*k+3+j]=gv[j];}}}}
