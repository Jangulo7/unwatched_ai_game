from parts import *
def clo(v,name='eyes/high-poly/high-poly'):
    vs=[];vt=[];f=[];ft=[]
    for l in open(D+name+'.obj'):
        if l.startswith('v '):vs.append([float(x) for x in l.split()[1:4]])
        elif l.startswith('vt '):vt.append([float(x) for x in l.split()[1:3]])
        elif l.startswith('f '):
            a=[p.split('/') for p in l.split()[1:]];q=[int(p[0])-1 for p in a];t=[int(p[1])-1 for p in a]
            if len(q)==3:q+=[q[0]];t+=[t[0]]
            f.append(q);ft.append(t)
    sc=[1,1,1];rows=[];on=0
    for l in open(D+name+'.mhclo'):
        p=l.split()
        if p and p[0] in('x_scale','y_scale','z_scale'):sc['xyz'.index(p[0][0])]=abs(v[int(p[1])]-v[int(p[2])])['xyz'.index(p[0][0])]/float(p[3])
        elif p and p[0]=='verts':on=1
        elif on and p and p[0] in('material','weights','delete_verts','obj_file'):on=0
        elif on and p:rows.append([float(x) for x in p])
    o=[]
    for r in rows[:len(vs)]:
        if len(r)==1:o.append(v[int(r[0])])
        else:o.append(sum(v[int(r[k])]*r[3+k] for k in range(3))+np.array(r[6:9])*sc)
    o=np.array(o);f=np.array(f);ft=np.array(ft);vt=np.array(vt);n=normals(o,f);keep=vt[ft].mean(1)[:,0]*0+((vt[ft][:,:,0].max(1)-vt[ft][:,:,0].min(1))>-1);big=~((vt[ft].mean(1)[:,0]>.87)&(vt[ft].mean(1)[:,1]<.13));f=f[big];ft=ft[big];k=f*100000+ft;u,inv=np.unique(k,return_inverse=True);return o[u//100000],n[u//100000],vt[u%100000],tri(inv.reshape(f.shape))

def tex(out,N=512,tint=(2.15,1.22,.58)):
    i=np.asarray(Image.open(D+'eyes/materials/brown_eye.png').convert('RGB').resize((N,N),3)).astype(float)/255;j=[]
    y,x=np.mgrid[:N,:N]/N
    from scipy.ndimage import map_coordinates as mc
    X=x.copy();Y=y.copy()
    for cx,cy in((.288,.708),(.706,.297)):
        d=np.hypot(x-cx,y-cy);f=1-.15*sm(.215,.125,d);m=d<.22;X[m]=(cx+(x-cx)*f)[m];Y[m]=(cy+(y-cy)*f)[m]
    i=np.stack([mc(i[...,k],[Y*N,X*N],order=1,mode='nearest') for k in range(3)],-1);x0,y0=x,y;x,y=X,Y
    a=i.copy();a=np.clip((a-.02)*1.42,0,1)
    for cx,cy in((.288,.708),(.706,.297)):
        d=np.hypot(x-cx,y-cy);ir=sm(.121,.112,d);l=a.mean(-1);b=np.stack([l*tint[0]+.045*tint[0]/1.35,l*tint[1]+.02*tint[1]/.72,l*tint[2]+.01*tint[2]/.36],-1)*(1+.5*sm(.03,.1,d)*sm(.115,.09,d))[...,None];pu=sm(.046,.040,d)[...,None];b=b*(1-pu)+.008*pu;rim=(sm(.090,.113,d)*sm(.128,.114,d))[...,None];b=b*(1-.6*rim);a=a*(1-ir[...,None])+b*ir[...,None]
    x,y=x0,y0
    for cx,cy in((.288,.708),(.706,.297)):
        d=np.hypot(x-cx,y-cy);m=d<.21;low=np.clip((y-cy)/.13,-1,1);g=1-.52*sm(.02,-.115,y-cy)-.22*sm(.10,.20,d);ir=sm(.137,.125,d);g=g*(1+ir*(.55*np.clip(low,0,1)-.10));a[m]*=np.clip(g,0.1,2)[m][:,None];a[m]=a[m]*np.array([1.0,.965,.94])
    Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)).save(out,quality=92)
def lash(out,W=1024,H=192,seed=2):
    import cairocffi as cairo
    s=cairo.ImageSurface(cairo.FORMAT_ARGB32,W,2*H);c=cairo.Context(s);R=np.random.RandomState(seed)
    for row,n,L in((0,170,.80),(1,60,.42)):
        for k in range(n):
            u=(k+R.rand()*.8)/n;l=L*(.6+.4*R.rand())*(.55+.45*np.sin(np.pi*min(1,u*1.0+.1)));x=u*W;le=(u-.5)*150+(R.rand()-.5)*34;y0=row*H+H-1
            for w,q in((4.2,.35),(3.2,.6),(2.2,.8),(1.3,1)):
                c.set_source_rgba(1,1,1,1);c.set_line_width(w);c.move_to(x,y0);c.curve_to(x+le*.1*q,y0-H*l*.4*q,x+le*.5*q,y0-H*l*.75*q,x+le*q,y0-H*l*q);c.stroke()
        c.rectangle(0,row*H+H-(26 if row==0 else 0),W,26);c.fill()
    a=np.frombuffer(s.get_data(),np.uint8).reshape(2*H,W,4)[...,3];Image.fromarray(a.copy()).save(out,quality=90)
def lashes(v):
    A=[];o=0
    for s,ex in(('l',joint(v,'eye.L____head')),('r',joint(v,'eye.R____head'))):
        for k in(1,2):
            a,b,t=split(np.array(groups[f'helper-{s}-eyelashes-{k}']));uv=VT[b].copy();d=np.linalg.norm(v[a]-ex,axis=1);uv-=uv.min(0);uv/=uv.max(0)
            if np.corrcoef(d,uv[:,1])[0,1]<0:uv[:,1]=1-uv[:,1]
            up=v[a][:,1].mean()>ex[1];uv[:,1]=uv[:,1]*.5+(.5 if up else 0);n=normals(v,F[groups[f'helper-{s}-eyelashes-{k}']]);p=v[a].copy();tp=np.clip((uv[:,1]-(.5 if up else 0))*2,0,1)[:,None];dr=(p-ex)/np.linalg.norm(p-ex,axis=1,keepdims=True);p=p+dr*tp*(.045 if up else .006)+np.array([0,.05 if up else -.006,0])*tp
            A.append((p,n[a],uv,t+o));o+=len(a)
    return [np.concatenate(q) for q in zip(*A)]

def lash_geo(v,seed=3):
    """curled lashes as real tapered strands growing from the lid edge"""
    R=np.random.RandomState(seed);P=[];N=[];I=[];G=[]
    for s in 'lr':
        ex=joint(v,f'eye.{s.upper()}____head');sg=1 if s=='l' else -1
        for k,n,LL in((2,64,.060),(1,0,.012)):
            u=np.unique(F[groups[f'helper-{s}-eyelashes-{k}']]);d=np.linalg.norm(v[u]-ex,axis=1);u=u[d<np.median(d)];o=u[np.argsort(v[u][:,0]*sg)];p=v[o];keep=np.r_[True,np.abs(np.diff(p[:,0]))>.004];o=o[keep];p=p[keep];x=(p[:,0]-p[0,0])/(p[-1,0]-p[0,0]);up=1 if v[o][:,1].mean()>ex[1] else -1
            for i in range(n):
                f=np.clip((i+R.rand())/n,.02,.99);r=np.array([np.interp(f,x,p[:,j]) for j in range(3)]);L=LL*(.55+.55*np.sin(np.pi*min(1,f*.85+.08)))*(.62+.5*R.rand())*(1+.35*np.clip((f-.45)/.5,0,1)*(up>0));out=sg*((f-.38)*1.1+(R.rand()-.5)*.22);b=len(P);src=o[np.argmin(np.abs(x-f))]
                for j,t in enumerate((0,.3,.6,.85,1)):
                    c=r+L*np.array([out*t,up*(1.0*t**1.7-.10*np.sin(np.pi*t)),(.95*t-.42*t*t)])+np.array([0,0,.004]);w=(.0022 if up>0 else .0018)*(1-t)**.7+.0004
                    for q in(-1,1):P.append(c+np.array([w*q,0,0]));N.append([0,.3*up,.95]);G.append(src)
                for j in range(4):a=b+j*2;I+=[[a,a+1,a+2],[a+1,a+3,a+2]]
    P=np.array(P);return P,np.array(N),np.tile([.5,.53],(len(P),1)),np.array(I),np.array(G)
