from parts import *
import cairocffi as cairo
def proj_layer(draw,N=1536,x0=-.95,x1=.95,y0=5.95,y1=7.85,ey=6.83):
    y0=ey-1.25;y1=ey+.65;s=cairo.ImageSurface(cairo.FORMAT_ARGB32,N,N);c=cairo.Context(s);c.scale(N/(x1-x0),-N/(y1-y0));c.translate(-x0,-y1);draw(c)
    a=np.frombuffer(s.get_data(),np.uint8).reshape(N,N,4)[...,[2,1,0,3]].astype(float)/255
    def samp(x,y):
        i=np.clip((x-x0)/(x1-x0)*N,0,N-1.01);j=np.clip((y1-y)/(y1-y0)*N,0,N-1.01);i0=i.astype(int);j0=j.astype(int);fx=(i-i0)[...,None];fy=(j-j0)[...,None]
        return (a[j0,i0]*(1-fx)+a[j0,i0+1]*fx)*(1-fy)+(a[j0+1,i0]*(1-fx)+a[j0+1,i0+1]*fx)*fy
    return samp
def headuv(u):return np.stack([(u[:,0]-.63)/.37,u[:,1]/.83],1)
def paint(v,N=2048,base='#d3997a',lip='#b65b55',brow='#4a3024',hair='#2f1d16',female=True,beard=None,browy=.21,seed=1):
    hi=np.array(groups['body']);vi,ti,tr=split(hi);nr=normals(v,F[hi])
    lm=np.linalg.norm(target('mouth/mouth-lowerlip-volume-incr'),axis=1)+np.linalg.norm(target('mouth/mouth-upperlip-volume-incr'),axis=1);lm=np.clip(lm/np.percentile(lm[lm>0],70),0,1)
    from scipy.spatial import cKDTree
    bv=v[:13380];k2=cKDTree(bv[:,:2]);inn=np.zeros(len(v));q=np.where((np.abs(bv[:,0])<.34)&(np.abs(bv[:,1]-bv[lm[:13380]>.4][:,1].mean())<.12)&(bv[:,2]>.5))[0]
    for i in q:inn[i]=np.clip((bv[k2.query_ball_point(bv[i,:2],.07)][:,2].max()-bv[i,2]-.05)/.04,0,1)
    att=np.concatenate([v,nr,lm[:,None],inn[:,None]],1);M=np.zeros((N,N,att.shape[1]));m=np.zeros((N,N),np.uint8);rast(headuv(VT[ti]),tr,att[vi],N,M,m)
    if (m==0).any():
        from scipy.ndimage import distance_transform_edt as dt;ii=dt(m==0,return_distances=False,return_indices=True);M=M[ii[0],ii[1]];p=M[...,:3];n=M[...,3:6];lipm=M[...,6];inm=M[...,7]
    ex,ey,ez=joint(v,'eye.L____head');mx=v[:13380][lm[:13380]>.4];my=mx[:,1].mean();R=np.random.RandomState(seed)
    c=np.ones(p.shape)*lin(srgb(base));x=np.abs(p[...,0]);y=p[...,1];z=p[...,2]
    g=lambda cx,cy,sx,sy:np.exp(-((x-cx)/sx)**2-((y-cy)/sy)**2)*(z>.6)
    red=.16*g(.40,ey-.36,.22,.17)+.10*g(0,ey-.40,.12,.10)+.10*g(0,my-.28,.2,.1)+.10*fbm(p,3.0,4,3)+.16*(np.abs(p[...,0])>4)*fbm(p,9,3,5)
    c*=1-red[...,None]*np.array([.05,.42,.38]);c*=(1+.10*(fbm(p,14,4,7)-.5)*2*.6)[...,None]
    c*=1-(g(.29,ey-.14,.17,.06)*.08)[...,None]*np.array([.7,1,.8])
    c*=1-(np.clip(-n[...,1],0,1)**2*.16)[...,None]
    d=np.sqrt((x-ex)**2+((y-ey)*1.0)**2)
    def draw(c_):
        for s in(-1,1):
            c_.save();c_.scale(s,1);hr=srgb(brow)
            for k in range(900 if female else 700):
                t=R.rand()**.9;bx=.115+t*.42;arch=.055*np.sin(min(1,t*1.32)*np.pi*.72)-(.075*max(0,t-.62)/.38);th=(.033 if female else .05)*(1-t*.72)*(min(1,.5+t*4));by=ey+browy+arch+(R.rand()-.5)*2*th;L=.05+.03*R.rand();a=(1.15-1.25*min(1,t*1.5))+(R.rand()-.5)*.35
                c_.set_source_rgba(*(hr*(.75+.5*R.rand())),.30);c_.set_line_width(.0042);c_.move_to(bx,by);c_.curve_to(bx+L*.4*np.cos(a),by+L*.4*np.sin(a),bx+L*.8,by+L*.5*np.sin(a),bx+L,by+L*.35*np.sin(a-.3));c_.stroke()
            c_.restore()
        if beard:
            for k in range(9000):
                bx=(R.rand()-.5)*1.5;by=my+.12-R.rand()*.85
                if (abs(bx)<.24 and abs(by-my)<.07):continue
                if by>my+.02 and .23<abs(bx)<.5:continue
                c_.set_source_rgba(*(srgb(beard)*(.7+.6*R.rand())),.5);c_.set_line_width(.006);c_.move_to(bx,by);c_.line_to(bx+(R.rand()-.5)*.02,by-.03);c_.stroke()
    L=proj_layer(draw,ey=ey)(p[...,0],y);A=L[...,3:]*((n[...,2]>-.1)&(z>.35)&(y>ey-1.24))[...,None]*sm(ey-1.22,ey-1.0,y)[...,None];c=c*(1-A)+lin(np.clip(L[...,:3]/np.maximum(L[...,3:],1e-3),0,1))*A
    lk=sm(.22,.95,lipm)[...,None]*(.70 if female else .72);lc=lin(srgb(lip))*(.8+.4*fbm(p*np.array([1,.25,1]),26,3,9))[...,None];c=c*(1-lk)+lc*lk
    inm=inm*(np.abs(y-my)<.13)*sm(.23,.15,x)*sm(.15,.5,lipm);c=c*(1-inm[...,None]*.8)+lin(srgb('#7a3a36'))*inm[...,None]*.8
    if (b0:=(z>.8)&(np.abs(y-ey)<.35)&(x<.62)).any():
        for q,amt,wd in((2,.93 if female else .5,.024),(1,.24 if female else .16,.012)):
            pts=[]
            for s in 'lr':
                u=np.unique(F[groups[f'helper-{s}-eyelashes-{q}']]);e0=joint(v,f'eye.{s.upper()}____head');d0=np.linalg.norm(v[u]-e0,axis=1);pts.append(v[u][d0<np.median(d0)])
            dd,_=cKDTree(np.concatenate(pts)).query(p[b0]);k=np.zeros(p.shape[:2]);k[b0]=np.exp(-(dd/wd)**2)*amt+np.exp(-(dd/(wd*4))**2)*amt*(.16 if q==2 else 0);k=np.clip(k,0,.95)[...,None];c=c*(1-k)+lin(srgb('#24120d'))*k
    if female:
        q=bv[(lm[:13380]>.12)];xm=np.percentile(q[:,0],99);cy=q[q[:,0]>xm*.9][:,1].mean();kc=np.clip(np.exp(-(np.maximum(0,np.abs(x-xm*.93)-.045)/.022)**2-((y-cy)/.030)**2)*.85*(z>.7),0,1)[...,None];c=c*(1-kc)+lin(srgb('#8f4a42'))*kc
    # mouth line, lash line, waterline
    ed=np.exp(-((d-(.150))/.016)**2)*(z>.8)*(.5 if female else .2)*sm(-.0,.06,y-ey);c*=1-ed[...,None]*np.array([.75,.8,.8])
    # scalp under the hair
    C=np.array([0,ey+.18,.18]);top=sm(.0,.18,(y-(ey+(.62 if female else .50)))+ (1.05-z)*1.05-np.maximum(0,(.62-x))*.12)*(y>ey-.75);nape=sm(-.05,-.35,z)*sm(ey-.75,ey-.45,y);sc=np.clip(np.maximum(top*(x<.72),nape),0,1)*.88;c=c*(1-sc[...,None])+lin(srgb(hair))*sc[...,None]*(.7+.6*fbm(p,30,2,4))[...,None]
    ro=np.clip(.50+.10*(fbm(p,40,3,2)-.5)-.10*g(0,ey-.2,.2,.5)-.16*lk[...,0]+.25*sc,0,1)
    img=Image.fromarray((unlin(c)*255).astype(np.uint8));h=fbm(p,60,3,12)*.5+fbm(p,120,2,13)*.5
    return img,ro,m,h
