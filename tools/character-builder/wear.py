from body import *
TI=np.array(groups['helper-tights'])
def cloth_base(B):
    q=F[TI];u,q=weld(q);p=B.v[u];att=np.c_[B.gw[u],np.zeros((len(u),3))];w=att[:,:11];w/=np.maximum(w.sum(1,keepdims=True),1e-9);mk=np.c_[B.handmask[u],B.footmask[u]]
    a=np.c_[att,mk];p,q,a=subdiv(p,q,a);return p,q,a
def bsmooth(p,q,it=8):
    e=border(q);b=np.unique(e);ix=np.full(len(p),-1);ix[b]=np.arange(len(b));x=p[b].copy()
    for _ in range(it):
        s=np.zeros_like(x);c=np.zeros(len(b))
        for i,j in((0,1),(1,0)):np.add.at(s,ix[e[:,i]],x[ix[e[:,j]]]);np.add.at(c,ix[e[:,i]],1)
        x=.5*x+.5*s/np.maximum(c,1)[:,None]
    p=p.copy();p[b]=x;return p
def garment(B,base,keep,off,smooth,folds=None,cut=None,rimw=.06,reg=None,pre=0):
    p,q,a=base;n=qn(p,q);c=p[q].mean(1);k=keep(c,a[q].mean(1),n[q].mean(1));q2=q[k];u,q2=weld(q2);p2=p[u];a2=a[u];nn=n[u]
    if pre:p2=lap(p2,q2,pre,.5)
    p2=p2+nn*(off(p[u],a2) if callable(off) else off)
    if smooth:p2=lap(bsmooth(p2,q2),q2,smooth,.5)
    if cut:p2=bsmooth(cut(p2,np.unique(border(q2))),q2,12)
    n2=qn(p2,q2)
    if folds:p2=p2+n2*folds(p2,a2)[:,None];n2=qn(p2,q2)
    return p2,q2,a2,n2
def push_out(p,ref_p,ref_n,off,pull=0):
    t=cKDTree(ref_p);d,i=t.query(p,k=4);h=np.zeros(len(p));N=np.zeros_like(p)
    for k in range(4):N+=ref_n[i[:,k]];h+=((p-ref_p[i[:,k]])*ref_n[i[:,k]]).sum(1)
    N/=np.linalg.norm(N,axis=1)[:,None];h/=4;return p+N*(np.clip(off-h,-pull,None))[:,None],N,i[:,0]
def wear_strap(path,ref,off,W_,th,B,gwref,n=60,closed=False,mat='leather',col=(1,1,1)):
    c=cr_(path,n,closed);
    for _ in range(9):
        c,N,i=push_out(c,ref[0],ref[1],off,.35);
        c=.5*c+.25*(np.roll(c,1,0)+np.roll(c,-1,0)) if closed else np.r_[c[:1],.5*c[1:-1]+.25*(c[:-2]+c[2:]),c[-1:]]
    c,N,i=push_out(c,ref[0],ref[1],off,.35)
    for _ in range(30):N=.5*N+.25*(np.roll(N,1,0)+np.roll(N,-1,0)) if closed else np.r_[N[:1],.5*N[1:-1]+.25*(N[:-2]+N[2:]),N[-1:]];N/=np.linalg.norm(N,axis=1)[:,None]
    P,Q=ribbon(c,N,W_,th,closed);m=len(P)//len(c);a=np.repeat(gwref[i],m,0);return P,Q,np.c_[a[:,:11],np.tile(col,(len(P),1))],c,N
def cr_(P,n,closed=False):
    from scipy.interpolate import CubicSpline
    P=np.array(P,float)
    if closed:P=np.r_[P,P[:1]]
    L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))];f=CubicSpline(L,P,bc_type='periodic' if closed else 'natural');return f(np.linspace(0,L[-1],n,endpoint=not closed))
def rigid(p,q,w,col):  # w = {group:weight}
    a=np.zeros((len(p),14))
    for k,x in w.items():a[:,GR.index(k)]=x
    a[:,11:14]=col;return p,q,a
def hexc(h):return lin(srgb(h))
def fr(n,up=(0,1,0)):
    z=np.array(n,float);z/=np.linalg.norm(z);x=np.cross(up,z);x/=np.linalg.norm(x);return np.stack([x,np.cross(z,x),z],1)
def wn(p,s,seed):return (fbm(p,s,3,seed)-.5)*2
def outfit(B,C):
    """C: colours and style. Returns list of parts"""
    L=[];add=lambda m,p,q,a:L.append((m,p,q,a))
    base=cloth_base(B);J=B.J;ya=J['armL'][1];hip=J['legL'][1];kn=J['kneeL'][1];an=J['ankleL'][1];neck=J['head'][1]-.62;fem=C.get('fem',1)
    arm=lambda a:a[:,3:7].sum(1);waist=hip+1.35;W_=lambda x:np.maximum(1e-6,x)
    # --- trousers
    def fT(p,a):
        kd=np.minimum(np.abs(p[:,1]-kn),2);y=p[:,1];return .035*wn(p*[1,2.2,1],2.2,1)+.03*np.sin(y*9+wn(p,1.6,2)*3)*np.exp(-(kd/.55)**2)+.03*np.sin(y*8+wn(p,1.5,3)*4)*np.exp(-((y-an-1.3)/.7)**2)
    p,q,a,n=garment(B,base,lambda c,a,n:(c[:,1]<waist+.2)&(c[:,1]>an+1.75)&(arm(a)<.5),lambda p,a:(.07+.05*sm(hip,kn,p[:,1]))[:,None],5,fT);a[:,11:14]=hexc(C['trouser']);add('cloth2',p,q,a);trs=(p,n,a)
    # --- knee pads
    for s,S in((1,'L'),(-1,'R')):
        k=J['knee'+S];m=(np.abs(p[:,1]-k[1])<.75)&(np.abs(p[:,0]-k[0])<.8)&(p[:,2]>k[2]-.1)
        gx,gy=np.meshgrid(np.linspace(-1,1,13),np.linspace(-1,1,15),indexing='ij');X=np.stack([k[0]+gx.ravel()*.40*np.sqrt(np.clip(1-.35*gy.ravel()**2,0,1)),k[1]+.02+gy.ravel()*.58*np.sqrt(np.clip(1-.3*gx.ravel()**2,0,1)),np.full(gx.size,k[2]+1.2)],1);r2=gx.ravel()**2+gy.ravel()**2
        t=cKDTree(p[m][:,:2]);d,i=t.query(X[:,:2],k=5);X[:,2]=p[m][i][:,:,2].mean(1)+.05+.10*np.clip(1-r2*.6,0,1);Q=np.array([[i*15+j,(i+1)*15+j,(i+1)*15+j+1,i*15+j+1] for i in range(12) for j in range(14)]);X=lap(X,Q,4)
        nn=qn(X,Q);X,Q,_=rim(X,Q,X,nn,.12);pp=rigid(X,Q,{'knee'+S:.55,'leg'+S:.45},hexc(C['leather']));add('leather',*pp)
        for yy in(-.42,.42):
            th=np.linspace(0,2*np.pi,28,endpoint=False);pth=[[k[0]+.7*np.cos(t_),k[1]+yy,k[2]+.7*np.sin(t_)] for t_ in th];P,Q,A,_,_=wear_strap(pth,(p[m|(np.abs(p[:,1]-k[1])<.9)&(np.sign(p[:,0])==s)],n[m|(np.abs(p[:,1]-k[1])<.9)&(np.sign(p[:,0])==s)]),.035,.075,.03,B,a[m|(np.abs(p[:,1]-k[1])<.9)&(np.sign(p[:,0])==s)],44,True,col=hexc(C['leather'])*.7);add('leather',P,Q,A)
    # --- boots
    top_=an+2.15
    def fB(p,a):return .03*np.sin(p[:,1]*10+wn(p,1.6,5)*3)*np.exp(-((p[:,1]-an-.35)/.45)**2)+.015*wn(p,3,6)
    p,q,a,n=garment(B,base,lambda c,a,n:(c[:,1]<top_)&(arm(a)<.5),lambda p,a:(.11+.11*sm(an+1.0,an+2,p[:,1])+.05*a[:,15])[:,None],6,fB,pre=4)
    lo=p[:,1]<B.ground+.22;p[:,1]=np.maximum(p[:,1],B.ground-.02);a[:,11:14]=hexc(C['boot']);n=qn(p,q);p,q,a=rim(p,q,a,n,.10);add('leather',p,q,a);n=qn(p,q)
    from scipy.spatial import ConvexHull
    for s,S in((1,'L'),(-1,'R')):
        f=p[(p[:,1]<B.ground+.55)&(np.sign(p[:,0])==s)][:,[0,2]];h=f[ConvexHull(f).vertices];h=cr_(h[::max(1,len(h)//16)],56,True);c=h.mean(0);lay=[(-.22,.97),(-.20,1.0),(-.02,1.02),(.10,1.02),(.13,.98)];P=np.concatenate([np.c_[c[0]+(h[:,0]-c[0])*r_,np.full(56,B.ground+y_),c[1]+(h[:,1]-c[1])*r_] for y_,r_ in lay]+[[[c[0],B.ground-.22,c[1]]]]);Q=[[i*56+k,i*56+(k+1)%56,(i+1)*56+(k+1)%56,(i+1)*56+k] for i in range(4) for k in range(56)]+[[280,(k+1)%56,k,280] for k in range(56)];Q=np.array(Q)
        if qn(P,Q)[56*2][[0,2]]@(P[56*2][[0,2]]-c)<0:Q=Q[:,::-1]
        add('rubber',*rigid(P,Q,{'knee'+S:1},hexc('#17120f')))
        k=J['ankle'+S];M=np.sign(p[:,0])==s
        for yy,ww in((.30,.10),(1.05,.10),(1.72,.13)):
            th=np.linspace(0,2*np.pi,28,endpoint=False);P,Q,A,cc,NN=wear_strap([[k[0]+.65*np.cos(t_),k[1]+yy+(.10*np.sin(t_) if yy<.5 else 0),k[2]+.65*np.sin(t_)] for t_ in th],(p[M],n[M]),.03,ww,.035,B,a[M],44,True,col=hexc(C['leather'])*.8);A[:,:11]=0;A[:,GR.index('knee'+S)]=1;add('leather',P,Q,A);i=np.argmax(cc[:,0]*s+cc[:,2]*.5);P,Q=boxmesh(cc[i]+NN[i]*.05,fr(NN[i]),[.10,ww*1.15,.03],.5);add('metal',*rigid(P,Q,{'knee'+S:1},hexc('#b98a45')))
    # --- shirt and jacket
    zf=lambda c:c[:,2]>.15
    if C.get('blouse'):
        p,q,a,n=garment(B,base,lambda c,a,n:(c[:,1]>waist-.0)&(c[:,1]<neck-.02-.42*np.clip(n[:,2],0,1))&(arm(a)<.35),-.02,8);a[:,11:14]=hexc(C['blouse']);add('silk',p,q,a)
        yv=lambda x,w:ya-1.15+(np.abs(x)-.04)/w
        def cutV(yb,w):
            def f(p,b):
                bb=b[(p[b][:,2]>-.5)&(np.abs(np.abs(p[b][:,0])-(.012+np.clip(p[b][:,1]-yb,0,9)*w+.15*sm(yb,yb+.5,p[b][:,1])))<.24)&(p[b][:,1]>yb-.3)];x=p[bb];s=np.sign(x[:,0]);hw=.012+np.clip(x[:,1]-yb,0,9)*w+.15*sm(yb,yb+.5,x[:,1]);p=p.copy();p[bb,0]=s*hw;return p
            return f
        yb=ya-1.25;w=.31;hw0=lambda y:np.interp(y,[waist-.5,waist+.4,ya-.6,neck],[.38,.44,.92,.86]);p,q,a,n=garment(B,base,lambda c,a,n:(c[:,2]>.0)&(np.abs(c[:,0])<hw0(c[:,1])+.24)&(c[:,1]>waist-.1)&(c[:,1]<neck-.2)&(arm(a)<.9)&~((c[:,2]>-1)&(np.abs(c[:,0])<.06+np.clip(c[:,1]-yb,0,9)*w+.15*sm(yb,yb+.5,c[:,1]))),lambda p,a:np.full((len(p),1),.13),7,lambda p,a:.02*wn(p,1.8,8),cutV(yb,w));p[:,0]*=1;a[:,11:14]=hexc(C['blazer']);p,q,a=rim(p,q,a,n,.07);add('wool',p,q,a);bz=(p,qn(p,q),a)
        for s in(-1,1):   # lapels
            t=np.linspace(0,1,26);y=yb-.02+t*(neck-.16-yb);x=s*(-.035+(y-yb)*w);z=np.interp(t,[0,1],[1.6,.2]);tr_=cKDTree(bz[0][bz[0][:,2]>-.2][:,:2]);src=bz[0][bz[0][:,2]>-.2]
            sl=[x_ for x_ in L if x_[0]=='silk'][0][1];sl=sl[sl[:,2]>-.3];ts_=cKDTree(sl[:,:2]);P=[];m=9;wd=np.interp(t,[0,.55,.72,.725,.80,1],[.12,.46,.60,.40,.50,.36])
            for i in range(26):
                for k in range(m):
                    u=k/(m-1);xx=x[i]+s*wd[i]*u;yy=y[i]+u*wd[i]*.18;d,j=tr_.query([xx,yy],k=6);P.append([xx,yy,max(src[j][:,2].max(),sl[ts_.query([xx,yy],k=7)[1]][:,2].max()+.05)+.045+.05*np.sin(np.pi*min(1,u*1.0))*(1-u*.6)])
            P=np.array(P);Z=P[:,2].reshape(26,m);
            for _ in range(8):Z[1:-1]=.5*Z[1:-1]+.25*(Z[:-2]+Z[2:])
            P[:,2]=Z.ravel()+.045-.30*sm(-.04,.12,np.abs(P[:,0])-hw0(P[:,1]));Q=np.array([[i*m+k,(i+1)*m+k,(i+1)*m+k+1,i*m+k+1] for i in range(25) for k in range(m-1)]);Q=Q if s<0 else Q[:,::-1]
            if qn(P,Q)[:,2].mean()<0:Q=Q[:,::-1]
            nn=qn(P,Q);d,j=cKDTree(bz[0]).query(P);A=bz[2][j].copy();A[:,11:14]=hexc(C['blazer'])*1.25;P,Q,A=rim(P,Q,A,nn,.05);add('wool',P,Q,A)
    # --- coat
    co=C.get('coatoff',.15);yb2=ya-3.2 if C.get('open') else ya-.55;wo=.17 if C.get('open') else .5;x0=.42 if C.get('open') else .02
    hw=lambda y:x0+np.clip(y-yb2,0,9)*wo*(1 if not C.get('open') else 1)
    if C.get('open'):hw=lambda y:np.interp(y,[waist-.5,waist+.4,ya-.6,neck],[.38,.44,.92,.86])
    def fC(p,a):
        y=p[:,1];ar=arm(a);el=J['foreL'][1];wr=J['wristL'][1];f=.035*wn(p*[1,1.3,1],1.5,11)
        f+=ar*(.026*np.sin((y+.35*p[:,2]*np.sign(p[:,0]))*8.5+wn(p,1.4,12)*3)*np.exp(-((y-el)/.62)**2)+.026*np.sin(y*9+wn(p,1.6,13)*5)*np.exp(-((y-wr-.35)/.5)**2)+.012*np.sin(y*6+p[:,2]*4+wn(p,1.3,14)*5)+.022*wn(p*[1.6,.7,1.6],1.3,17))
        f+=(1-ar)*(.035*np.sin(y*7+np.abs(p[:,0])*3+wn(p,1.2,15)*4)*np.exp(-((y-waist-.25)/.6)**2)+.03*np.sin((np.abs(p[:,0])*1.2+y)*5+wn(p,1.1,16)*3));return f
    def cutC(p,b):
        bb=b[(p[b][:,2]>.1)&(np.abs(p[b][:,0])<1.25)&(p[b][:,1]<neck)&(p[b][:,1]>waist-.1)&(np.abs(np.abs(p[b][:,0])-hw(p[b][:,1]))<.22)];p=p.copy();p[bb,0]=np.sign(p[bb,0])*hw(p[bb,1]);return p
    keep=lambda c,a,n:(c[:,1]>np.where(arm(a)>.5,-99,waist-.15))&(a[:,14]<.35)&(c[:,1]<neck-.02)&~((c[:,2]>.1)&(np.abs(c[:,0])<hw(c[:,1]))&(c[:,1]>(waist-9 if C.get('open') else yb2)))
    p,q,a,n=garment(B,base,keep,lambda p,a:(co-.07*np.exp(-((p[:,1]-waist-.2)/.55)**2)*(1-arm(a))+.02*arm(a)+.09*arm(a)*sm(J['foreL'][1]+.6,J['wristL'][1],p[:,1])+.0*arm(a))[:,None],9,fC,cutC);a[:,11:14]=hexc(C['coat']);n=qn(p,q);ct=(p.copy(),n.copy(),a.copy());ctq=q.copy();p,q,a=rim(p,q,a,n,.09);add('coat',p,q,a)
    if C.get('open'):
        tc=cKDTree(ct[0]);L2=[]
        for m_,p_,q_,a_ in L:
            if m_ in('wool','silk'):
                p_=p_.copy()
                for _ in range(3):
                    d,i=tc.query(p_);h=((p_-ct[0][i])*ct[1][i]).sum(1);k=(d<.5)*np.clip(h+.05,0,.4)*sm(-.10,.02,np.abs(p_[:,0])-hw(p_[:,1]));p_-=ct[1][i]*k[:,None]
            L2.append((m_,p_,q_,a_))
        L[:]=L2
    body=ct[2][:,3:7].sum(1)<.45;cb=(ct[0][body],ct[1][body],ct[2][body])
    # skirt of the coat
    if C.get('skirt',1):
        nu,nv=72,18;yT=waist+.10;hem=hip-.75 if C.get('hemh') else kn+.75;gap=C.get('gap',.62);ti_=np.unique(F[TI]);hips=B.v[ti_[(B.gw[ti_][:,3:7].sum(1)<.25)&(B.handmask[ti_]<.05)]];hips=hips[(np.abs(hips[:,1]-hip)<3)];r=np.random.RandomState(3);P=[]
        for j in range(nv+1):
            v_=j/nv;y=yT+(hem-yT)*v_;sl=hips[(np.abs(hips[:,1]-max(y,hip-.4))<.42)];rx=np.percentile(np.abs(sl[:,0]),97)*1.0;zc=(sl[:,2].max()+sl[:,2].min())/2;rz=(sl[:,2].max()-sl[:,2].min())/2
            rx=min(rx,1.9)
            for i in range(nu+1):
                th=gap*(.75+.5*v_)+(2*np.pi-2*gap*(.75+.5*v_))*i/nu;fl=.17+.60*v_**1.25;fo=(.02+.16*v_**1.3)*(np.sin(th*7+.8*np.sin(th*2+1)+v_*.7)*.6+np.sin(th*12+2)*.3);R_=1;P.append([np.sin(th)*(rx+fl+fo),y+(.10*np.cos(th*2)*v_),zc+np.cos(th)*(rz+fl*.95+fo)])
        P=np.array(P);Q=np.array([[j*(nu+1)+i,j*(nu+1)+i+1,(j+1)*(nu+1)+i+1,(j+1)*(nu+1)+i] for j in range(nv) for i in range(nu)]);nn=qn(P,Q)
        if (nn*(P-[0,0,0])).sum(1).mean()<0:Q=Q[:,::-1];nn=-nn
        A=np.zeros((len(P),14));vv=np.repeat(np.arange(nv+1)/nv,nu+1);lw=sm(.12,.95,vv)*.80;sd=sm(-.75,.75,P[:,0]);A[:,0]=1-lw;A[:,GR.index('legL')]=lw*sd;A[:,GR.index('legR')]=lw*(1-sd);A[:,11:14]=hexc(C['coat']);sk=(P.copy(),nn.copy(),A.copy());P,Q,A=rim(P,Q,A,nn,.08);add('coat',P,Q,A)
        ref=(np.r_[cb[0],sk[0]],np.r_[cb[1],sk[1]],np.r_[cb[2][:,:14],sk[2]])
    else:ref=(cb[0],cb[1],cb[2][:,:14])
    hp_,hq_,ha_,hn_=garment(B,base,lambda c,a,n:(c[:,1]>waist-.9)&(c[:,1]<neck+.1)&(arm(a)<.75),co+.05,14);hull=(np.r_[hp_,sk[0]] if C.get('skirt',1) else hp_,np.r_[hn_,sk[1]] if C.get('skirt',1) else hn_,np.r_[ha_[:,:14],sk[2]] if C.get('skirt',1) else ha_[:,:14])
    # collar / hood
    nu=60;P=[];g0=C.get('collar_gap',.75);tn=cKDTree(ref[0])
    prof_=[(.16,-.40,.10),(.12,-.06,.10),(.12,.22,.12),(.17,.34,.16),(.27,.30,.25),(.42,.08,.36),(.52,-.18,.42)] if C.get('hood') is None else [(0,-.12,0),(.02,.14,.06),(.05,.42,.18),(.16,.62,.40),(.34,.56,.66),(.50,.30,.80),(.52,.02,.74),(.40,-.16,.52)]
    for j,(o1,h1,o2) in enumerate(prof_):
        for i in range(nu+1):
            th=g0+(2*np.pi-2*g0)*i/nu;bk=(1-np.cos(th))/2;o=o1*(1-bk)*.9+o2*bk+ .03*np.sin(th*9+j)*(j>2);h=h1*(.65+.35*bk);P.append([np.sin(th)*(.74+o),neck-.28+h-.75*(1-bk)**1.4,-.02+np.cos(th)*(.70+o)+.25*(1-bk)])
    P=np.array(P);Q=np.array([[j*(nu+1)+i,j*(nu+1)+i+1,(j+1)*(nu+1)+i+1,(j+1)*(nu+1)+i] for j in range(len(prof_)-1) for i in range(nu)]);A=np.zeros((len(P),14));A[:,1]=1;A[:,11:14]=hexc(C['coat'])*.92;P2,Q2,A2=subdiv(P,Q,A)
    if qn(P2,Q2)[0]@(P2[0]-[0,P2[0][1],0])>0:Q2=Q2[:,::-1]
    if not C.get('scarf'):add('coat2',P2,Q2,A2)
    cn=qn(P2,Q2);cn=cn*np.sign((cn*(P2*[1,0,1])).sum(1))[:,None];up=cKDTree(P2)
    if not C.get('open'):
        P,Q,A,sc,sn=wear_strap([[0,ya-.62,1.6],[0,ya-1.6,1.8],[0,waist,1.6],[0,hip-.35,1.8]],hull,.03,.13,.03,B,hull[2],60,col=hexc(C['coat'])*.8);add('coat2',P,Q,A)
        for i in range(4,58,9):P,Q=boxmesh(sc[i]+sn[i]*.05,fr(sn[i]),[.05,.05,.02],.9);add('metal',*rigid(P,Q,{'top':1} if sc[i][1]>waist else {'b':1},hexc('#c79a52')))
    if C.get('scarf'):
        for j,(y,r_,t_,al) in enumerate(((-.16,1.04,.30,.02),(.14,.90,.25,-.16))):
            a_=np.linspace(0,2*np.pi,44,endpoint=False);c_=np.stack([np.sin(a_)*r_,neck-.12+y+np.cos(a_)*(-.34-al),np.cos(a_)*r_+.02],1)+.02*np.sin(a_*7+j)[:,None];P,Q=tube(c_,t_*(1+.16*np.sin(a_*5+j)+.1*np.sin(a_*11)),12,True);a0=np.zeros((len(P),14));P,Q,_=subdiv(P,Q,a0);P=P+qn(P,Q)*(.03*np.sin(np.arctan2(P[:,0],P[:,2])*26+P[:,1]*14))[:,None]
            if (qn(P,Q)*(P-c_.mean(0))).sum(1).mean()<0:Q=Q[:,::-1]
            add('wool',*rigid(P,Q,{'top':.8,'head':.2},hexc(C['scarf'])))
    if C.get('beanie'):
        H_=hair.Head(B.v0);nu,nv=60,16;P=[]
        for j in range(nv+1):
            for i in range(nu):
                az=i/nu*360;e0=np.interp(min(az,360-az),[0,60,95,180],[24,12,2,-18]);u=j/nv;prf=[(0,.10),(0,.17),(9,.19),(15,.18),(15.5,.13)];x_=j
                e=e0+prf[j][0] if j<5 else e0+15.5+(90-e0-15.5)*(j-4)/(nv-4);o=prf[j][1] if j<5 else .13+.10*np.sin((j-4)/(nv-4)*np.pi)**.7+.05*(j-4)/(nv-4);o+=.012*np.sin(az*np.pi/180*30);P.append(H_.on(hair.D(np.float64(az),np.float64(min(e,89.5)))[None],np.array([o]))[0])
        P=np.array(P);Q=np.array([[j*nu+i,j*nu+(i+1)%nu,(j+1)*nu+(i+1)%nu,(j+1)*nu+i] for j in range(nv) for i in range(nu)])
        if (qn(P,Q)*(P-H_.C)).sum(1).mean()<0:Q=Q[:,::-1]
        add('wool',*rigid(P,Q,{'head':1},hexc(C['beanie'])))
    # --- belt, harness, pouches
    bw=waist+.02;th=np.linspace(0,2*np.pi,40,endpoint=False);full=hull
    P,Q,A,bc,bn=wear_strap([[1.6*np.sin(t_),bw-.06*np.cos(t_),1.35*np.cos(t_)] for t_ in th],full,.05,.17,.05,B,full[2],110,True,col=hexc(C['leather']));A[:,:11]=0;A[:,0]=.75;A[:,1]=.25;add('leather',P,Q,A)
    at=lambda ang:int(np.argmin(np.abs(np.angle(np.exp(1j*(np.arctan2(bc[:,0],bc[:,2])-ang))))))
    i=at(0);P,Q=boxmesh(bc[i]+bn[i]*.09,fr(bn[i]),[.24,.21,.035],.6);add('metal',*rigid(P,Q,{'b':.75,'top':.25},hexc('#c79a52')));P,Q=boxmesh(bc[i]+bn[i]*.12,fr(bn[i]),[.14,.115,.03],.5);add('metal',*rigid(P,Q,{'b':.75,'top':.25},hexc('#3a3f45')))
    for ang,s in C.get('pouch',[(.95,(.30,.36,.17)),(-.95,(.26,.30,.16)),(1.75,(.30,.42,.20)),(-1.75,(.33,.34,.20)),(2.45,(.24,.30,.15))]):
        i=at(ang);c=bc[i]+bn[i]*(s[2]+.05)-np.array([0,.26,0]);R_=fr(bn[i]*[1,0,1]);w={'b':1}
        P,Q=boxmesh(c,R_,s,.45);add('leather',*rigid(P,Q,w,hexc(C['leather'])*.9));P,Q=boxmesh(c+R_@np.array([0,s[1]*.50,.03]),R_,[s[0]*1.05,s[1]*.55,s[2]*1.02],.5);add('leather',*rigid(P,Q,w,hexc(C['leather'])*1.15));P,Q=boxmesh(c+R_@np.array([0,s[1]*.02,s[2]+.05]),R_,[.05,.09,.025],.5);add('metal',*rigid(P,Q,w,hexc('#c79a52')))
    chest=full
    if C.get('strap',1):
        S0=np.array([-.95,ya+.55,.1]);P,Q,A,sc,sn=wear_strap([[1.45,waist+.1,.2],[1.05,waist+1.0,1.2],[.25,ya-1.0,1.5],[-.55,ya-.05,1.2],[-.98,ya+.62,.15],[-.75,ya-.2,-1.2],[.3,ya-1.6,-1.4],[1.25,waist+.3,-.9]],chest,.045,.14,.045,B,chest[2],120,True,col=hexc(C['leather']));add('leather',P,Q,A)
        i=int(np.argmin(np.linalg.norm(sc-[-.2,ya-.55,1.5],axis=1)));P,Q=boxmesh(sc[i]+sn[i]*.08,fr(sn[i],up=sc[i+1]-sc[i-1]),[.19,.10,.035],.6);add('metal',*rigid(P,Q,{'top':1},hexc('#c79a52')))
    # --- layered shoulder guard, right... weathered ceramic and brass
    if C.get('guard'):
        S='R';s=-1;sh=J['arm'+S];tt=cKDTree(ct[0]);cp,cq,ca=ct[0],ctq,ct[2]
        for k in(2,1,0):
            y1=sh[1]+.66-k*.46;y0=y1-.80;ang=lambda c:np.arctan2(c[:,2]-sh[2],s*(c[:,0]-sh[0]+s*.30));c=cp[cq].mean(1);w_=1.35-.12*k;m=(np.sign(c[:,0])==s)&(c[:,1]<y1)&(c[:,1]>y0)&(np.abs(ang(c))<w_)&(s*c[:,0]>s*sh[0]-.42)
            u,q=weld(cq[m]);X=lap(bsmooth(cp[u],q,10),q,10,.5);X=X+qn(X,q)*(.17+.05*(2-k));a0=ca[u][:,:14].copy();X,q,a0=subdiv(X,q,a0);a0[:,11:14]=hexc(C['guard']);nn=qn(X,q);bd=border(q);lo=bd[(X[bd].mean(1)[:,1]<X[:,1].min()+.30)]
            X=X+nn*(.05*sm(X[:,1].min()+.35,X[:,1].min(),X[:,1]))[:,None];X2,Q2,A2_=rim(X,q,a0,nn,.06);add('ceramic',X2,Q2,A2_)
            o_=np.unique(bd);o_=o_[np.argsort(np.arctan2(X[o_][:,1]-X[:,1].mean(),X[o_][:,2]-X[:,2].mean()))];e=X[o_]
            for _ in range(3):e=.5*e+.25*(np.roll(e,1,0)+np.roll(e,-1,0))
            P,Q=tube(e,.026,6,True);aa=a0[cKDTree(X).query(P)[1]].copy();aa[:,11:14]=hexc('#b98a45');add('metal',P,Q,aa)
        k=J['fore'+S]*.35+J['wrist'+S]*.65;d,i=tt.query(k+np.array([s*.8,0,.1]));c=ct[0][i]+ct[1][i]*.08;R_=fr(ct[1][i]);w={'fore'+S:1};P,Q=boxmesh(c,R_,[.24,.42,.07],.7);add('metal',*rigid(P,Q,w,hexc('#2a3138')));P,Q=boxmesh(c+R_@[0,.05,.06],R_,[.16,.24,.03],.6);add('glow',*rigid(P,Q,w,hexc('#ffb45a')))
        for yy in(-.28,.28):
            m=ct[2][:,GR.index('fore'+S)]>.5;t_=np.linspace(0,2*np.pi,28,endpoint=False);P,Q,A,_,_=wear_strap([[k[0]+.6*np.cos(x_),k[1]+yy,k[2]+.6*np.sin(x_)] for x_ in t_],(ct[0][m],ct[1][m]),.03,.07,.03,B,ct[2][m],40,True,col=hexc(C['leather'])*.8);add('leather',P,Q,A)
    # cuffs
    for S in 'LR':
        m=ct[2][:,GR.index('fore'+S)]>.5;y=J['wrist'+S][1]+.22;c=J['wrist'+S];t_=np.linspace(0,2*np.pi,28,endpoint=False);P,Q,A,_,_=wear_strap([[c[0]+.5*np.cos(x_),y,c[2]+.5*np.sin(x_)] for x_ in t_],(ct[0][m],ct[1][m]),.02,.08,.03,B,ct[2][m],40,True,col=hexc(C['coat'])*.8);add('coat2',P,Q,A)
    # --- gloves
    hf=F[np.array(groups['body'])];hf=hf[B.handmask[hf].min(1)>.02];u,q=weld(hf);p=B.v[u]+qn(B.v[u],q)*.022;w=B.gw[u];a=np.c_[w/w.sum(1,keepdims=True),np.tile(hexc(C['glove']),(len(u),1))];add('leather',p,q,a)
    n3=lap(ct[1],ctq,25,.5,fix=1);n3/=np.linalg.norm(n3,axis=1)[:,None];return L,(ct[0],n3,.10+.56*sm(neck-1.5,neck-.5,ct[0][:,1])*sm(.35,-.35,ct[0][:,2])*(np.abs(ct[0][:,0])<1.5))
def colour_ao(L,B):
    """cheap ambient occlusion + wear into vertex colours: rays against a voxel grid of everything"""
    allp=np.concatenate([x[1] for x in L]);t=cKDTree(allp);out=[]
    for m,p,q,a in L:
        n=qn(p,q);occ=np.zeros(len(p))
        for d,r,w in((.22,.12,.5),(.5,.28,.35),(1.0,.55,.25)):
            c=t.query_ball_point(p+n*d,r*.9,return_length=True);occ+=w*np.clip(c/(18*(r/.12)**1.3),0,1)
        A=adj(len(p),q);dg=np.maximum(np.asarray(A.sum(1)).ravel(),1);occ=(A@occ/dg+occ)/2;curv=((p-A@p/dg[:,None])*n).sum(1);cv=np.clip(curv/.02,-1,1)
        a=a.copy();k=(1-.55*np.clip(occ,0,1))*(1+.22*cv)*(1+.10*wn(p,1.2,21));dirt=sm(B.ground+3.2,B.ground,p[:,1])*.35;a[:,11:14]*=(k*(1-dirt))[:,None];out.append((m,p,q,a))
    return out
