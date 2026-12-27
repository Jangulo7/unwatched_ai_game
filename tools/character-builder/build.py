import sys;from wear import *;from exp import pack
CF={}
CF['jo']=dict(tex=1536,blink=.97,sm=.50,gaze=5.5,skin=dict(browy=.195,brow='#5a4030',hair='#3b281d'),hair=dict(tip=3.75,part=-.25),wear=dict(coat='#c8952f',open=1,blouse='#efe2cf',blazer='#232f52',trouser='#2b2f38',leather='#6a3f24',boot='#4a2a1b',glove='#4b2d1d',guard='#ddd6c6'))
M='macrodetails/';EX='expression/units/caucasian/'
CF['bruno']=dict(tex=1024,eye='eye',spec={M+'caucasian-male-old':.72,M+'caucasian-male-young':.28,M+'universal-male-old-averagemuscle-averageweight':.40,M+'universal-male-old-averagemuscle-maxweight':.32,M+'universal-male-young-averagemuscle-averageweight':.28,'nose/nose-scale-horiz-incr':.45,'nose/nose-hump-incr':.35,'head/head-square':.4,'eyebrows/eyebrows-trans-down':.3,EX+'mouth-corner-puller':.25,'*eyes/eye-scale-incr':.2},scale=.104,skin=dict(base='#c08a68',lip='#a3614f',brow='#2e2823',hair='#4a4540',female=False,beard='#5a524a',seed=4),hair=dict(kind='short',L=.5,n=170,mask=30),col='#5d564f',lash=0,wear=dict(coat='#3d5a62',trouser='#33363c',leather='#5b3a26',boot='#2c3136',glove='#40291c',scarf='#a88a4c',beanie='#4b2f2b',strap=0,coatoff=.20,gap=.10,hemh=1,collar_gap=.35,pouch=[(1.75,(.30,.42,.20)),(-1.75,(.33,.34,.20))]))
CF['amparo']=dict(tex=1024,eye='eye_g',spec={M+'caucasian-female-old':.45,M+'caucasian-female-young':.55,M+'universal-female-old-averagemuscle-averageweight':.45,M+'universal-female-young-averagemuscle-averageweight':.55,'head/head-round':.3,'mouth/mouth-scale-horiz-incr':.3,EX+'mouth-corner-puller':.35,'*eyes/eye-scale-incr':.4,'nose/nose-scale-horiz-incr':.2,'*cheek/cheek-bones-incr':.3},scale=.106,skin=dict(base='#cf9a78',lip='#a85a50',brow='#40231a',hair='#5a2e1a',seed=7),hair=dict(kind='long',tip=5.15,part=.25,seed=9),col='#4a2010',wear=dict(coat='#7c4335',trouser='#2f343d',leather='#6a4327',boot='#33302e',glove='#54341f',scarf='#c2b89f',strap=1,coatoff=.16,gap=.10,hemh=1,collar_gap=.35))
CF['teo']=dict(tex=1024,eye='eye_b',spec={M+'caucasian-male-young':1,M+'universal-male-young-averagemuscle-averageweight':1,M+'proportions/male-young-averagemuscle-averageweight-idealproportions':.5,'head/head-oval':.4,'chin/chin-width-incr':.2,EX+'mouth-corner-puller':.25,'*eyes/eye-scale-incr':.3},scale=.103,skin=dict(base='#dca27f',lip='#b06a5c',brow='#5a3f22',hair='#8a6a3e',female=False,beard=None,seed=11),hair=dict(kind='short',L=1.0,n=420,part=.5,lift=.08),col='#8a6231',lash=0,wear=dict(coat='#59613f',trouser='#2d3642',leather='#6b4a2c',boot='#3b2d22',glove='#4a3420',scarf='#46607a',strap=1,coatoff=.17,gap=.10,hemh=1,collar_gap=.35))
def person(k,out,dbg=0):
    c=CF[k]
    if k=='jo':from jo1 import JO as spec
    else:spec=c['spec']
    B=Body(spec,c.get('scale',.107));v0=B.v0;L,ct=outfit(B,c['wear']);L=colour_ao(L,B);R=[];ms={}
    for m,p,q,a in L:ms.setdefault(m,[]).append(part(m,B,p,q,a[:,:14],m))
    for m,x in ms.items():R.append(merge(x,m))
    # head and neck skin
    hi=np.array(groups['body']);cc=v0[F[hi]];keep=(cc[:,:,1].min(1)>B.J['head'][1]-1.55)&(np.abs(cc[:,:,0]).max(1)<1.3);vi,ti,tr_=split(hi[keep]);n=normals(B.v,F[hi]);X='expression/units/caucasian/';bl=target(X+'eye-left-closure')+target(X+'eye-right-closure');bl=bl*c.get('blink',.97);smi=target(X+'mouth-corner-puller')*c.get('sm',.5)+((target('cheek/l-cheek-trans-up')+target('cheek/r-cheek-trans-up'))*.10+(target(X+'eye-left-slit')+target(X+'eye-right-slit'))*.06 if k=='jo' else 0)
    pass
    fl=lambda d,ix:(B.delta(d)[ix]*B.scale*[-1,1,-1])
    def sk(name,p,nr,uv,i,ix=None,w=None,**e):
        d=dict(n=name,p=B.fin(p),nr=nr*[-1,1,-1],uv=uv,i=i,**e)
        if ix is not None:w=B.gw[ix]
        if w is None:w=np.zeros((len(p),11));w[:,2]=1
        a,b=top4(w);d['si']=a.astype(np.uint8);d['sw']=b;return d
    R.append(sk('skin',B.v[vi],n[vi],np.clip(SK.headuv(VT[ti]),.002,.998),tr_,vi,m0=fl(bl,vi),m1=fl(smi,vi),n1=(normals(B.v+B.delta(smi),F[hi])[vi]-n[vi])*[-1,1,-1]))
    if k=='jo':
        for g_ in():
            a,b,t=split(np.array(groups[f'helper-{g_}-teeth']));q=B.v[a].copy();q[:,2]+=.02;q[:,1]-=.035;nn=normals(B.v,F[groups[f'helper-{g_}-teeth']])[a];nn=nn*np.sign((nn*(q-[0,q[0,1],.7])).sum(1))[:,None];R.append(sk('teeth',q,nn,VT[b],t))
    a,b,uv,t=eyes.clo(v0);cl=np.where(a[:,:1]>0,joint(v0,'eye.L____head')[None],joint(v0,'eye.R____head')[None]);ga=np.radians(c.get('gaze',0))*np.sign(cl[:,0]);da=a-cl;a=cl+np.stack([da[:,0]*np.cos(ga)+da[:,2]*np.sin(ga),da[:,1],da[:,2]*np.cos(ga)-da[:,0]*np.sin(ga)],1);b=(a-cl)/np.linalg.norm(a-cl,axis=1,keepdims=True);R.append(sk('eye',a,b,uv,t))
    A=[];o=0
    if c.get('lash',1):
        a,b,uv,t=eyes.lashes(v0);gl=np.concatenate([split(np.array(groups[f'helper-{s}-eyelashes-{j}']))[0] for s in 'lr' for j in(1,2)])
        if k=='jo':a,b,uv,t,gl=eyes.lash_geo(v0)
        R.append(sk('lash',a,b,uv,t,m0=fl(bl,gl),m1=fl(smi,gl)))
    if k=='jo':   # thin golden glasses
        ex,ey,ez=joint(B.v,'eye.L____head');bv=B.v[:13380];zf=eyes.clo(v0)[0][:,2].max()+.105;tf=cKDTree(bv[bv[:,2]>.3][:,:2]);fz=bv[bv[:,2]>.3];G_=[];hw_,hh=.226,.205;cx=ex+.022;th=np.linspace(0,2*np.pi,80);ox=cx+hw_*np.cos(th);oy=ey-.03+hh*np.sin(th);zf=max(zf,max(fz[tf.query_ball_point([a_,b_],.05)][:,2].max()+.030+.16*a_*a_ for a_,b_ in zip(ox,oy)));hx=lambda y_,z_:(lambda m:np.abs(bv[m][:,0]).max())((np.abs(bv[:,1]-y_)<.09)&(np.abs(bv[:,2]-z_)<.10))+.022
        for s in(-1,1):
            th=np.linspace(0,2*np.pi,56,endpoint=False);X=cx+hw_*np.sign(np.cos(th))*np.abs(np.cos(th))**.90;Y=ey-.03+hh*np.sign(np.sin(th))*np.abs(np.sin(th))**.90;Z=zf-.16*X**2;C_=np.stack([s*X,Y,Z],1);G_.append(tube(C_,.0098,8,True))
            ct_=np.array([[s*(cx+hw_),ey+.045,zf-.16*(cx+hw_)**2],[s*(cx+hw_+.035),ey+.055,zf-.14],[s*(hx(ey+.05,.80)-.005),ey+.05,.80],[s*(hx(ey+.05,.62)-.030),ey+.048,.62]]);G_.append(tube(cr_(ct_,26),.0095,8))
            rr=np.linspace(0,1,7);P_=np.concatenate([np.stack([s*(cx+(X-cx)*r_),ey-.03+(Y-ey+.03)*r_,zf-.16*(cx+(X-cx)*r_)**2+.012*(1-r_**2)],1) for r_ in rr]);Q_=np.array([[j*56+i,j*56+(i+1)%56,(j+1)*56+(i+1)%56,(j+1)*56+i] for j in range(6) for i in range(56)]);nl=np.tile([0,0,1.],(len(P_),1))+np.c_[(P_[:,0]-s*cx)*.5,(P_[:,1]-ey)*.5,P_[:,0]*0];nl/=np.linalg.norm(nl,axis=1,keepdims=True);R.append(sk('lens',P_,nl,np.zeros((len(P_),2)),tri(Q_)))
        xi=cx-hw_;bg_=np.array([[-xi-.004,ey+.05,zf-.01],[-xi*.45,ey+.092,zf+.012],[0,ey+.102,zf+.018],[xi*.45,ey+.092,zf+.012],[xi+.004,ey+.05,zf-.01]]);G_.append(tube(cr_(bg_,16),.0095,8))
        for p_,q_ in G_:
            if (qn(p_,q_)*(p_-p_.mean(0))).sum()<0:q_=q_[:,::-1]
            n_=qn(p_,q_);R.append(sk('gold',p_,n_,np.zeros((len(p_),2)),tri(q_)))
    # hair collides with the finished coat
    H=dict(c['hair']);kind=H.pop('kind','long');h=getattr(hair,kind)(B,ct,**H);w=np.zeros((len(h['p']),11));y=h['p'][:,1];hw=sm(B.J['head'][1]-1.6,B.J['head'][1]-.2,y);w[:,2]=hw;w[:,1]=1-hw;R.append(sk('hair',h['p'],h['nr'],h['uv'],h['i'],w=w,tg=h['tg']*[-1,1,-1]))
    if c.get('hat'):
        for m,p,q,a in c['hat'](B):R.append(part(m,B,p,q,a,m))
    print(k,'verts',sum(len(r['p']) for r in R),'tris',sum(len(r['i']) for r in R));pack(R,out,k,B.joints());return B
def painted(k,B):
    c=CF[k];i=SK.paint(B.v0,N=c['tex'],**c['skin'])[0];i.save(k+'_skin.jpg',quality=88)
