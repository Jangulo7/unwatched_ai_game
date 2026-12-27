import numpy as np
from PIL import Image
from scipy.spatial import cKDTree
N=512;R=np.random.RandomState(5)
def per(o0,oc,seed):
    r=np.random.RandomState(seed);f=np.fft.fft2(r.randn(N,N));k=np.hypot(np.fft.fftfreq(N)[:,None]*N,np.fft.fftfreq(N)*N);f*=np.exp(-((np.log(np.maximum(k,.5)/o0))**2)/(2*oc**2))/np.maximum(k,1)**.6;x=np.real(np.fft.ifft2(f));x=(x-x.mean())/x.std();return np.clip(.5+x*.2,0,1)
p=R.rand(2600,2)*N;t=cKDTree(p,boxsize=N);y,x=np.mgrid[:N,:N];d,_=t.query(np.stack([y.ravel(),x.ravel()],1),k=2);l=np.clip((d[:,1]-d[:,0])/5,0,1).reshape(N,N)**.6;l=l*.75+.25*per(40,.6,2)
a=np.sin(x/N*2*np.pi*64);b=np.sin(y/N*2*np.pi*64);w=np.where((((x*128//N)+(y*128//N))%2)==0,np.abs(a),np.abs(b))*.7+.3*per(60,.8,3)
z=per(5,.9,4)*.6+per(24,.7,6)*.4
Image.fromarray((np.stack([l,w,z],-1)*255).clip(0,255).astype(np.uint8)).save('detail.jpg',quality=93,subsampling=0)
