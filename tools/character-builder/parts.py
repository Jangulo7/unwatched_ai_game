from mh import *
from numba import njit
import math
from PIL import Image
def split(fi):
    """faces -> unique (v,vt) pairs, triangles"""
    f=F[fi];ft=FT[fi];k=f.astype(np.int64)*100000+ft;u,inv=np.unique(k,return_inverse=True);inv=inv.reshape(f.shape)
    return (u//100000).astype(int),(u%100000).astype(int),tri(inv)
@njit(cache=True)
def rast(uv,tr,att,N,out,mask):
    for t in range(tr.shape[0]):
        a,b,c=tr[t];x0,y0=uv[a,0]*N,(1-uv[a,1])*N;x1,y1=uv[b,0]*N,(1-uv[b,1])*N;x2,y2=uv[c,0]*N,(1-uv[c,1])*N
        d=(x1-x0)*(y2-y0)-(x2-x0)*(y1-y0)
        if abs(d)<1e-12:continue
        for y in range(max(0,int(min(y0,y1,y2))-2),min(N,int(max(y0,y1,y2))+3)):
            for x in range(max(0,int(min(x0,x1,x2))-2),min(N,int(max(x0,x1,x2))+3)):
                px,py=x+.5,y+.5;w1=((px-x0)*(y2-y0)-(x2-x0)*(py-y0))/d;w2=((x1-x0)*(py-y0)-(px-x0)*(y1-y0))/d;w0=1-w1-w2
                m=min(w0,w1,w2);e=-2.2/ max(1.,math.sqrt(abs(d)))
                if m>=e and (m>=0 or mask[y,x]==0):
                    for k in range(att.shape[1]):out[y,x,k]=w0*att[a,k]+w1*att[b,k]+w2*att[c,k]
                    mask[y,x]=1 if m>=0 else (mask[y,x])
def maps(vi,ti,tr,att,N):
    out=np.zeros((N,N,att.shape[1]),np.float64);m=np.zeros((N,N),np.uint8);rast(VT[ti],tr,att[vi],N,out,m);return out,m
def noise(p,s,seed=0):
    p=p*s+seed*17.31;i=np.floor(p);f=p-i;f=f*f*(3-2*f)
    def h(q):
        n=np.sin(q[...,0]*127.1+q[...,1]*311.7+q[...,2]*74.7)*43758.5453;return n-np.floor(n)
    r=0
    for a in(0,1):
        for b in(0,1):
            for c in(0,1):
                w=(f[...,0] if a else 1-f[...,0])*(f[...,1] if b else 1-f[...,1])*(f[...,2] if c else 1-f[...,2]);r=r+w*h(i+np.array([a,b,c]))
    return r
def fbm(p,s,o=4,seed=0):
    r=0;a=.5
    for k in range(o):r=r+a*noise(p,s*2**k,seed+k);a*=.5
    return r/(1-.5**o)
def sm(a,b,x):
    t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def srgb(h):return np.array([int(h[i:i+2],16)/255 for i in(1,3,5)])
def lin(c):return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
def unlin(c):
    c=np.clip(c,0,1);return np.where(c<=.0031308,c*12.92,1.055*c**(1/2.4)-.055)
