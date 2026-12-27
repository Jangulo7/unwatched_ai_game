from parts import *
from scipy.spatial import cKDTree
import cairocffi as cairo
class Head:
    def __init__(s,v,off=None):
        s.ey=joint(v,'eye.L____head');s.C=np.array([0,s.ey[1]+.28,.12]);b=v[:13380]
        c=b[(b[:,1]>s.ey[1]-1.0)];d=c-s.C;r=np.linalg.norm(d,axis=1);d/=r[:,None];keep=~((np.abs(c[:,0])>.70)&(c[:,1]<s.ey[1]+.35)&(c[:,1]>s.ey[1]-.6));s.d=d[keep];s.r=r[keep]
        s.b=b;s.n=normals(v,F[groups['body']])[:13380];s.t=cKDTree(b);s.v=v
    def R(s,d):
        w=np.exp((d@s.d.T-1)*140);return (w@s.r)/w.sum(-1)
    def on(s,d,o=0.):
        d=d/np.linalg.norm(d,axis=-1,keepdims=True);return s.C+d*(s.R(d)+o)[...,None]
def D(az,el):
    a,e=np.radians(az),np.radians(el);return np.stack([np.sin(a)*np.cos(e),np.sin(e)*np.ones_like(a),np.cos(a)*np.cos(e)],-1)
def cr(P,n):
    P=np.array(P);L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1)**.5)]
    from scipy.interpolate import PchipInterpolator as I
    f=I(L,P);q=f(np.linspace(0,L[-1],200));l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))];u=np.linspace(0,l[-1],n);return np.stack([np.interp(u,l,q[:,k]) for k in range(3)],-1)
def cards(H,curves,push=None):
    P=[];N=[];U=[];I=[];T=[];o=0
    for pts,W,tile,taper,n in curves:
        c=cr(pts,n)
        if push is not None:c=push(c)
        tg=np.gradient(c,axis=0);tg/=np.linalg.norm(tg,axis=1)[:,None]
        ax=H.C*np.array([1,0,1])+np.array([0,1,0])*np.minimum(c[:,1:2],H.C[1])-np.array([0,0,.0]);ou=c-ax;ou/=np.linalg.norm(ou,axis=1)[:,None]
        sd=np.cross(ou,tg);sd/=np.linalg.norm(sd,axis=1)[:,None]+1e-9;nn=np.cross(tg,sd);t=np.linspace(0,1,n);w=W*np.interp(t,[0,.12,.8,1],[.55,1,1,taper])
        for k,a in enumerate((-1,-.33,.33,1)):
            P.append(c+sd*(a*w)[:,None]-nn*(W*.32*a*a));q=nn+sd*a*.45;N.append(q/np.linalg.norm(q,axis=1)[:,None]);U.append(np.stack([np.full(n,(tile+ (a+1)/2*.96+.02)/8),1-t],-1));T.append(tg)
        for k in range(3):
            for i in range(n-1):a=o+k*n+i;b=a+n;I+=[a,b,a+1,b,b+1,a+1]
        o+=4*n
    return dict(p=np.concatenate(P),nr=np.concatenate(N),uv=np.concatenate(U),tg=np.concatenate(T),i=np.array(I))
def pusher(H,face=.05):
    def f(c):
        c=c.copy()
        for it in range(10):
            d,i=H.t.query(c);n=H.n[i];h=((c-H.b[i])*n).sum(1);up=H.b[i][:,1]>5.3;k=np.clip(face-h,0,None)*(d<1.2)*up;c[1:]+=(n*k[:,None])[1:]
            d,i=H.ct_t.query(c);n=H.ct[1][i];h=((c-H.ct[0][i])*n).sum(1);k=np.clip(H.ct[2][i]-h,0,.6)*(d<1.2);c[1:]+=(n*k[:,None])[1:]
            c[2:-1]=c[2:-1]*.5+(c[1:-2]+c[3:])*.25
        return c
    return f
def long(B,ct,seed=4,tip=3.75,part=.30,f0=50):
    H=Head(B.v0);H.ct=ct;H.ct_t=cKDTree(ct[0]);R=np.random.RandomState(seed);Q=[]
    def pl(t):e=np.radians(f0+t*(118-f0));return np.array([part*(1-.5*t),np.sin(e),np.cos(e)])
    def sweep(t,s,A,el,o,W,tile,L,n=22,jx=0,jz=0,taper=.45):
        a=pl(t)+np.array([s*.02,0,0]);a/=np.linalg.norm(a);b=D(np.float64(A),np.float64(el));w=np.arccos(np.clip(a@b,-1,1));pts=[]
        for k in(0,.18,.4,.65,.85,1):
            d=(np.sin((1-k)*w)*a+np.sin(k*w)*b)/np.sin(w);pts.append(H.on(d[None],np.array([.015+o*min(1,.4+k)*1.0+.05*np.sin(k*np.pi)]))[0])
        e=pts[-1];y=e[1]
        while y>L+.45:
            y-=.45;f=(e[1]-y)/(e[1]-L);pts.append(np.array([e[0]*(1+.02*f)+jx*f,y,e[2]*(1-.0*f)+jz*f]))
        pts.append(np.array([e[0]*1.0+jx,L,e[2]+jz]));Q.append((pts,W,tile,taper,n))
    for lay,(o,W,n1) in enumerate(((.03,.21,14),(.07,.17,17),(.11,.12,18))):
        for s in(-1,1):
            for i in range(n1):
                u=(i+.5*(lay%2))/(n1-1+.5);A=s*(66+u*116+(R.rand()-.5)*4);t=min(1,.02+u*1.05);fr=u<.20
                sweep(t,s,A,-10-6*u,o+R.rand()*.02,W*(.85+.3*R.rand()),(R.randint(5) if lay==2 else R.randint(3)),(tip+.35 if fr else tip-.35*np.sin(u*np.pi))+(R.rand()-.5)*.3,jx=s*(.02 if fr else -.10-.08*u),jz=(.62-u*.5 if fr else -.62+.42*u))
    for s in(-1,1):
        for k,(A,o) in enumerate(((50,.03),(55,.05),(61,.07),(66,.09),(46,.045))):sweep(.01+.02*k,s,s*A,-22-2*k,o,.10,3+k%2,tip+.35+.15*k,jx=s*(.04),jz=.42-.03*k)
    # soft fringe: leaves the side parting, crosses the forehead, then falls
    sg=-np.sign(part)
    def wisp(A,el,t0,W,tile,o=.0):
        a=pl(t0);a/=np.linalg.norm(a);az0=np.degrees(np.arctan2(a[0],a[2]));e0=np.degrees(np.arcsin(a[1]));P=[H.on(a[None],np.array([.02]))[0]]
        for ka,ke,q in((.34,.10,.085),(.62,.27,.12),(.83,.52,.115),(.95,.78,.09),(1,1,.065)):P.append(H.on(D(np.float64(az0+(A-az0)*ka),np.float64(e0+(el-e0)*ke))[None],np.array([q+o]))[0])
        Q.append((P,W,tile,.22,18))
    n=17
    for i in range(n):   # full, soft locks that open away from the parting
        u=(i+.35*(R.rand()-.5))/(n-1);wisp(sg*(-20+78*u),1.0-16*abs(u-.12)**1.35+(2.8 if i%2 else -2.2)+(R.rand()-.5)*2.5,.005+.09*((i*7)%n)/n,.165+.03*R.rand(),5+i%2,.006+.022*((i*5)%n)/n)
    n=8
    for i in range(n):
        u=(i+.3*(R.rand()-.5))/(n-1);wisp(-sg*(24+34*u),-3-15*u+(R.rand()-.5)*2,.005+.06*((i*3)%n)/n,.15+.02*R.rand(),5+i%2,.006+.018*((i*5)%n)/n)
    for i in range(6):
        u=(i+R.rand()*.6)/6;wisp(sg*(-34+96*u),-1-15*abs(u-.35)-3*R.rand(),.01+.06*R.rand(),.045,7,.035)
    return cards(H,Q,pusher(H))
def short(B,ct,seed=6,L=.75,part=.35,n=300,front=30,back=1.,lift=.05,mask=None):
    H=Head(B.v0);R=np.random.RandomState(seed);Q=[];i=np.arange(2600)+.5;ph=np.arccos(1-2*i/2600);th=np.pi*(1+5**.5)*i;d=np.stack([np.cos(th)*np.sin(ph),np.cos(ph),np.sin(th)*np.sin(ph)],1)
    az=np.abs(np.degrees(np.arctan2(d[:,0],d[:,2])));el=np.degrees(np.arcsin(d[:,1]));line=np.interp(az,[0,30,50,62,75,95,115,140,180],[front,front+2,front+5,20,-4,14,-12,-40,-46]);k=el>line
    if mask:k&=(el<mask)&(az>68)
    d=d[k];d=d[R.permutation(len(d))[:n]]
    for q in d:
        c=[];x=q.copy();l=L*(.75+.5*R.rand())*(.55+.45*sm(-.3,.6,q[1]));jit=(R.rand()-.5)*.5
        for s in range(6):
            c.append(H.on(x[None],np.array([.01+(lift+.05*R.rand()*(s>0))*np.sin(min(1,s/3)*np.pi/2)+(.10*sm(.5,1,q[1]) if s in(2,3) else 0)]))[0]);u=max(sm(.25,.85,x[1]),sm(.2,.55,x[2]));f=np.array([part*(1 if x[0]>.18 else -1)+jit,0,-back])*u+np.array([jit*.4,-1,-.35])*(1-u);f-=x*(f@x);f/=np.linalg.norm(f);x=x+f*l/6;x/=np.linalg.norm(x)
        Q.append((c,.10+.05*R.rand(),R.randint(5),.4,7))
    return cards(H,Q)
def tex(out,W=2048,Hh=1024,seed=3):
    s=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,Hh);c=cairo.Context(s);R=np.random.RandomState(seed);w=W/8
    for k in range(8):
        dens=[620,560,520,330,270,430,400,60][k];c.save();c.rectangle(k*w,0,w,Hh);c.clip();clump=R.rand(9)*.84+.08 if k<5 else np.array([.36,.62]);cg=.40+.5*R.rand(9)
        for i in range(dens):
            f=R.beta(1.2,1.2) if k<5 else R.beta(1.7,1.7);j=int(np.argmin(np.abs(clump-f)));x=(.03+.94*f)*w+k*w;g=np.clip(cg[j]+(R.rand()-.5)*.55,.12,1);l=1-(R.rand()**2.0)*(.45 if k<5 else .34);st=0 if R.rand()<.92 else R.rand()*.15;b=(R.rand()-.5)*w*.07;x2=x+(k*w+(.25+.5*clump[j])*w-x)*(.10 if k<3 else .30 if k<5 else .50);W0=1.2+1.6*R.rand()
            for wd,q in((W0,.72),(W0*.62,1.)):
                c.set_source_rgba(g,g,g,1);c.set_line_width(wd);c.move_to(x,st*Hh);c.curve_to(x+b,Hh*.3*q,x-b,Hh*.6*l*q,x+(x2-x)*q,Hh*l*q);c.stroke()
        c.restore()
    a=np.frombuffer(s.get_data(),np.uint8).reshape(Hh,W,4);g=a[...,0].astype(float);al=a[...,3].astype(float);col=np.where(al>0,g/np.maximum(al,1)*255,128);q=lambda z,n:np.round(np.clip(z,0,255)/n)*n;Image.fromarray(np.stack([q(col,12),q(al,17),al*0],-1).clip(0,255).astype(np.uint8)).save(out,optimize=True)
