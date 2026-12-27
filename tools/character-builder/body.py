from parts import *
import skin as SK,eyes,hair
from scipy.spatial import cKDTree
GR=['b','top','head','armL','foreL','armR','foreR','legL','kneeL','legR','kneeR']
def grp(b):
    s=b[-1] if b[-2:-1]=='.' else '';n=b.split('.')[0]
    if n.startswith('upperarm'):return 'arm'+s
    if n.startswith(('lowerarm','wrist','finger','metacarpal')):return 'fore'+s
    if n.startswith('upperleg'):return 'leg'+s
    if n.startswith(('lowerleg','foot','toe')):return 'knee'+s
    if n in('spine05','spine04','root') or n.startswith('pelvis'):return 'b'
    if n.startswith(('spine','breast','clavicle','shoulder','neck01','neck02')):return 'top'
    return 'head'
def rot(a,b):
    a=a/np.linalg.norm(a);b=b/np.linalg.norm(b);c=np.cross(a,b);d=a@b;K=np.array([[0,-c[2],c[1]],[c[2],0,-c[0]],[-c[1],c[0],0]]);return np.eye(3)+K+K@K/(1+d)
def axr(ax,t):
    ax=ax/np.linalg.norm(ax);K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]);return np.eye(3)+np.sin(t)*K+(1-np.cos(t))*K@K
def tr(R,p,q):return (R,q-R@p)            # x -> R(x-p)+q
def ap(T,x):return x@T[0].T+T[1]
def comp(A,B):return (A[0]@B[0],A[0]@B[1]+A[1])
WB=None
def wmat():
    global WB
    if WB is None:
        names=list(W);M_=np.zeros((len(V),len(names)))
        for k,b in enumerate(names):
            for i,x in W[b]:M_[i,k]=x
        M_/=np.maximum(M_.sum(1,keepdims=True),1e-9);WB=(names,M_)
    return WB
class Body:
    def __init__(s,spec,scale=.107,curl=1.):
        s.v0=shape(spec);v=s.v0;s.scale=scale;B=bones(v);I=(np.eye(3),np.zeros(3));T={};J={};down=np.array([0,-1.,0])
        for S in 'LR':
            sh,_,_=B['upperarm01.'+S];el=B['lowerarm01.'+S][0];wr=B['wrist.'+S][0]
            sx=1 if S=='L' else -1;dU=np.array([.17*sx,-1,0]);dU/=np.linalg.norm(dU);dF=np.array([.07*sx,-1,.04]);dF/=np.linalg.norm(dF);R1=rot(el-sh,dU);sh2=sh.copy();el2=sh2+dU*np.linalg.norm(el-sh);A=tr(R1,sh,sh2);R2=rot(R1@(wr-el),dF)@R1;Fo=tr(R2,el,el2);wr2=ap(Fo,wr)
            T['arm'+S]=A;T['fore'+S]=Fo;J['arm'+S]=sh2;J['fore'+S]=el2;J['wrist'+S]=wr2
            # hand hangs straight, fingers curl
            k3=B['finger3-1.'+S][0];Rh=rot(R2@(k3-wr),down)@R2;H=tr(Rh,wr,wr2);T['hand'+S]=H
            p=lambda n:ap(H,B[n+'.'+S][0]);f2,f5=p('finger2-1'),p('finger5-1');ax=f5-f2;tipd=ap(H,B['finger3-3.'+S][1]);pal=np.cross(ax,k3-wr);th=p('finger1-3');nrm=np.cross(ax,down);nrm/=np.linalg.norm(nrm);sg=np.sign((th-(f2+f5)/2)@nrm) or 1
            J['palm'+S]=(f2+f5)/2
            cu=curl*(.80 if S=='L' else 1.0);gp=[]
            for f in range(2,6):
                C=H;sgn=None
                for j,a in zip((1,2,3),(1.05,1.15,.75)):
                    n=f'finger{f}-{j}.{S}';h=ap(C,B[n][0]);best=None
                    t=ap(C,B[n][1])-h
                    if sgn is None:sgn=1 if (axr(ax,.3)@t-t)@nrm*sg>0 else -1
                    C=comp(tr(axr(ax,sgn*a*cu),h,h),C);T[n]=C;gp.append(h)
                    if j==3:gp.append(ap(C,B[n][1]))
            J['grip'+S]=np.mean(gp,0)
            C=H
            for j,a in zip((1,2,3),(.45,.60,.60)):
                n=f'finger1-{j}.{S}';h=ap(C,B[n][0]);t=ap(C,B[n][1])-h;q=nrm*sg*.42+(f5-f2)/np.linalg.norm(f5-f2)*.85-np.array([0,.25,0]);R=axr(np.cross(t,q),a*curl);C=comp(tr(R,h,h),C);T[n]=C
            hp=B['upperleg01.'+S][0];kn=B['lowerleg01.'+S][0];an=B['foot.'+S][0];R1=rot(kn-hp,down);kn2=hp+down*np.linalg.norm(kn-hp);T['leg'+S]=tr(R1,hp,hp);R2=rot(R1@(an-kn),down)@R1;T['knee'+S]=tr(R2,kn,kn2);an2=ap(T['knee'+S],an);yaw=B['foot.'+S][1]-an;T['foot'+S]=tr(axr(down,np.arctan2(-yaw[0],yaw[2])*-.75),an,an2);J['leg'+S]=hp;J['knee'+S]=kn2;J['ankle'+S]=an2
        J['head']=B['neck03'][0];names,M_=wmat();s.J=J
        out=np.zeros_like(v);vh=np.c_[v,np.ones(len(v))]
        gw=np.zeros((len(v),11));Ts=[]
        for k,b in enumerate(names):
            g=grp(b);n=b.split('.')[0];S=b[-1]
            if b in T:t=T[b]
            elif n.startswith(('wrist','metacarpal','finger')):t=T['hand'+S]
            elif n.startswith(('foot','toe')):t=T['foot'+S]
            else:t=T.get(g,I)
            Ts.append(t);out+=M_[:,k:k+1]*ap(t,v);gw[:,GR.index(g)]+=M_[:,k]
        s.M=M_;s.Ts=Ts;s.names=names;s.v=out;s.gw=gw
        s.R=np.einsum('vk,kij->vij',M_,np.array([t[0] for t in Ts]))
        s.ground=out[np.unique(F[groups['helper-tights']])][:,1].min();s.handmask=sum(M_[:,k] for k,b in enumerate(names) if b.startswith(('wrist','finger','metacarpal')))
        s.footmask=sum(M_[:,k] for k,b in enumerate(names) if b.startswith(('foot','toe')))
        s.tree=None
    def delta(s,d):return np.einsum('vij,vj->vi',s.R,d)
    def fin(s,p):   # dm, facing +z -> metres, facing -z, soles on the ground
        q=(p-np.array([0,s.ground-.22,0]))*s.scale;return q*np.array([-1,1,-1])
    def joints(s):
        o={k:s.fin(np.array(x)).round(4).tolist() for k,x in s.J.items()};return o
def top4(w):
    i=np.argsort(-w,1)[:,:4];x=np.take_along_axis(w,i,1);x/=np.maximum(x.sum(1,keepdims=True),1e-9);return i,x
# ---------- polygon helpers
def weld(q):  # faces on global verts -> compact
    u,i=np.unique(q,return_inverse=True);return u,i.reshape(q.shape)
def subdiv(p,q,att):
    """catmull-clark on quads (degenerate quads allowed); att is interpolated linearly"""
    n=len(p);e=np.concatenate([q[:,[k,(k+1)%4]] for k in range(4)]);es=np.sort(e,1);u,inv,cnt=np.unique(es,axis=0,return_inverse=True,return_counts=True);inv=inv.reshape(4,-1).T
    fp=p[q].mean(1);fa=att[q].mean(1);ep=p[u].mean(1);ea=att[u].mean(1);sf=np.zeros_like(ep);np.add.at(sf,inv.ravel(),np.repeat(fp,4,0));bd=cnt==1;ep2=np.where(bd[:,None],ep,(ep*2+sf)/(2+cnt[:,None]))
    vf=np.zeros_like(p);nf=np.zeros(n);np.add.at(vf,q.ravel(),np.repeat(fp,4,0));np.add.at(nf,q.ravel(),1);ve=np.zeros_like(p);ne=np.zeros(n)
    for k in(0,1):np.add.at(ve,u[:,k],ep);np.add.at(ne,u[:,k],1)
    ve/=np.maximum(ne,1)[:,None];vf/=np.maximum(nf,1)[:,None];N=np.maximum(ne,3)[:,None];pn=(vf+2*ve+(N-3)*p)/N
    vb=np.zeros_like(p);nb=np.zeros(n);ub=u[bd]
    for a,b in((0,1),(1,0)):np.add.at(vb,ub[:,a],p[ub[:,b]]);np.add.at(nb,ub[:,a],1)
    B=nb>0;pn[B]=.75*p[B]+.25*vb[B]/nb[B][:,None]
    E=n+inv;C=n+len(u)+np.arange(len(q));Q=np.concatenate([np.stack([q[:,k],E[:,k],C,E[:,(k-1)%4]],1) for k in range(4)]);return np.concatenate([pn,ep2,fp]),Q,np.concatenate([att,ea,fa])
def adj(n,q):
    from scipy.sparse import coo_matrix
    e=np.concatenate([q[:,[k,(k+1)%4]] for k in range(4)]);r=np.r_[e[:,0],e[:,1]];c=np.r_[e[:,1],e[:,0]];k=r!=c;A=coo_matrix((np.ones(k.sum()),(r[k],c[k])),(n,n)).tocsr();A.data[:]=1;return A
def border(q):
    e=np.concatenate([q[:,[k,(k+1)%4]] for k in range(4)]);e=e[e[:,0]!=e[:,1]];s=np.sort(e,1);u,i,c=np.unique(s,axis=0,return_index=True,return_counts=True);return e[i[c==1]]
def lap(p,q,it,k=.5,fix=None,cot=True):
    A=adj(len(p),q);d=np.maximum(np.asarray(A.sum(1)).ravel(),1)[:,None];b=np.unique(border(q));kk=np.full((len(p),1),k)
    if fix is None:kk[b]=0
    for _ in range(it):p=p+kk*(A@p/d-p)
    return p
def qn(p,q):return normals(p,q)
def rim(p,q,att,n,th=.05,depth=.12):
    """turn the cut edges inwards so cloth has thickness"""
    e=border(q);b=np.unique(e);m=np.full(len(p),-1);m[b]=np.arange(len(b))+len(p);p2=p[b]-n[b]*th
    q2=np.stack([e[:,1],e[:,0],m[e[:,0]],m[e[:,1]]],1);return np.concatenate([p,p2]),np.concatenate([q,q2]),np.concatenate([att,att[b]])
def part(name,B,p,q,att,mat,col=(1,1,1),ao=None,split_=False):
    """att = 11 group weights + optional rgb"""
    n=qn(p,q);w=att[:,:11];i,x=top4(w);c=att[:,11:14] if att.shape[1]>11 else np.ones((len(p),3))
    return dict(n=mat,p=B.fin(p),nr=n*np.array([-1,1,-1]),c=c,si=i.astype(np.uint8),sw=x,i=tri(q))
def merge(L,mat):
    o=0;R={k:[] for k in('p','nr','c','si','sw','i')}
    for d in L:
        for k in R:R[k].append(d[k]+(o if k=='i' else 0))
        o+=len(d['p'])
    r={k:np.concatenate(x) for k,x in R.items()};r['n']=mat;return r
def boxmesh(c,R,s,bev=.25,seg=2):
    """rounded box as quads: centre, rotation (cols = axes), half sizes"""
    g=np.linspace(-1,1,seg*2+2);P=[];Q=[];o=0;m=len(g)
    for a in range(3):
        for sg in(-1,1):
            u,vv=np.meshgrid(g,g,indexing='ij');x=np.zeros((m*m,3));x[:,a]=sg;x[:,(a+1)%3]=u.ravel();x[:,(a+2)%3]=vv.ravel();P.append(x)
            for i in range(m-1):
                for j in range(m-1):
                    k=[o+i*m+j,o+(i+1)*m+j,o+(i+1)*m+j+1,o+i*m+j+1];Q.append(k if sg>0 else k[::-1])
            o+=m*m
    x=np.concatenate(P);s=np.array(s,float);r=bev*s.min();x=x*s;inn=np.clip(x,-(s-r),s-r);d=x-inn;l=np.linalg.norm(d,axis=1,keepdims=True);x=np.where(l>1e-9,inn+d/np.maximum(l,1e-9)*r,x);k=np.round(x,5);u,i,inv=np.unique(k,axis=0,return_index=True,return_inverse=True);x=x[i];Q=inv.ravel()[np.array(Q)]
    return np.array(c)+x@np.array(R).T,Q
def tube(pts,r,seg=8,closed=False,rx=None):
    P=[];n=len(pts);pts=np.array(pts,float);t=np.gradient(pts,axis=0) if not closed else np.roll(pts,-1,0)-np.roll(pts,1,0);t/=np.linalg.norm(t,axis=1)[:,None];u=np.cross(t[0],[0.31,.5,.81]);r=np.broadcast_to(r,(n,))
    for i in range(n):
        u=u-t[i]*(u@t[i]);u/=np.linalg.norm(u);w=np.cross(t[i],u);a=np.arange(seg)/seg*2*np.pi;P.append(pts[i]+r[i]*(np.cos(a)[:,None]*u+np.sin(a)[:,None]*w))
    Q=[]
    for i in range(n if closed else n-1):
        for k in range(seg):Q.append([i*seg+k,i*seg+(k+1)%seg,((i+1)%n)*seg+(k+1)%seg,((i+1)%n)*seg+k])
    return np.concatenate(P),np.array(Q)
def ribbon(c,nrm,W_,th,closed=False,round_=0.):
    """strap along points c lying on a surface with normals nrm"""
    n=len(c);t=(np.roll(c,-1,0)-np.roll(c,1,0)) if closed else np.gradient(c,axis=0);t/=np.linalg.norm(t,axis=1)[:,None];s=np.cross(nrm,t);s/=np.linalg.norm(s,axis=1)[:,None];W_=np.broadcast_to(W_,(n,))[:,None]
    pr=[(-1,-.5),(-1,.7),(-.8,1),(0,1+round_),(.8,1),(1,.7),(1,-.5)];P=np.stack([c+s*W_*a+nrm*th*b for a,b in pr],1).reshape(-1,3);m=len(pr);Q=[]
    for i in range(n if closed else n-1):
        j=(i+1)%n
        for k in range(m-1):Q.append([i*m+k,j*m+k,j*m+k+1,i*m+k+1])
    Q=np.array(Q)
    # outward check
    q=Q[m//2-1];a=np.cross(P[q[1]]-P[q[0]],P[q[2]]-P[q[0]])
    if a@nrm[0]<0:Q=Q[:,::-1]
    return P,Q
