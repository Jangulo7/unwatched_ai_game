import numpy as np, json, os, functools
D=os.path.join(os.environ.get('MAKEHUMAN_DIR','makehuman-master'),'makehuman/data/')
V=[];VT=[];F=[];FT=[];G=[];groups={};cur=None
for l in open(D+'3dobjs/base.obj'):
    if l.startswith('v '):V.append([float(x) for x in l.split()[1:4]])
    elif l.startswith('vt '):VT.append([float(x) for x in l.split()[1:3]])
    elif l.startswith('g '):cur=l[2:].strip()
    elif l.startswith('f '):
        a=[p.split('/') for p in l.split()[1:]];groups.setdefault(cur,[]).append(len(F));F.append([int(p[0])-1 for p in a]+([int(a[0][0])-1] if len(a)==3 else []));FT.append([int(p[1])-1 for p in a]+([int(a[0][1])-1] if len(a)==3 else []))
V=np.array(V);VT=np.array(VT);F=np.array(F);FT=np.array(FT)
@functools.lru_cache(None)
def target(n):
    i=[];d=[]
    for l in open(D+'targets/'+n+'.target'):
        if l[0]!='#' and l.strip():
            p=l.split();i.append(int(p[0]));d.append([float(x) for x in p[1:4]])
    o=np.zeros_like(V);
    if i:o[i]=d
    return o
def almond(v,a):
    """lengthen the eye opening, lift its outer corner and flatten both lids; the eyeball itself is left alone"""
    ex,ey,ez=joint(v,'eye.L____head');lid=np.concatenate([np.unique(F[groups[f'helper-l-eyelashes-{k}']]) for k in(1,2)]);cx=(v[lid][:,0].min()+v[lid][:,0].max())/2;hw=(v[lid][:,0].max()-v[lid][:,0].min())/2;cy=np.median(v[lid][:,1]);o=v.copy()
    x=np.abs(v[:,0]);sg=np.sign(v[:,0]);u=(x-cx)/hw;y=v[:,1]-cy;g=np.exp(-np.clip(np.abs(u)-.9,0,None)**2/.18-(y/.17)**4)*(v[:,2]>.6);g[np.concatenate([np.unique(F[groups[f'helper-{s}-eye']]) for s in 'lr'])]=0
    t=np.clip((u+.15)/1.15,0,1.15);t=t*t*(3-2*np.minimum(t,1));ti=np.clip((-u-.35)/.65,0,1)
    dx=.012*t*a;dy=(.017*t-.003*ti-y*(np.where(y>0,.07,.10)+.34*np.clip(np.abs(u),0,1)**2.2))*a
    o[:,0]+=sg*dx*g;o[:,1]+=dy*g;o[:,2]-=dx*g*.45;return o
def shape(spec):
    v=V.copy()
    for k,w in spec.items():
        if k=='_almond':continue
        if k.startswith('*'):
            for s in 'lr':v=v+w*target(k[1:].replace('/','/'+s+'-',1))
        else:v=v+w*target(k)
    if spec.get('_almond'):v=almond(v,spec['_almond'])
    return v
skel=json.load(open(D+'rigs/default.mhskel'));W=json.load(open(D+'rigs/default_weights.mhw'))['weights']
def joint(v,n):return v[skel['joints'][n]].mean(0)
def bones(v):return {b:(joint(v,q['head']),joint(v,q['tail']),q['parent']) for b,q in skel['bones'].items()}
def tri(fs):return np.concatenate([fs[:,[0,1,2]],fs[:,[0,2,3]]])
def normals(v,f):
    t=tri(f);a=np.cross(v[t[:,1]]-v[t[:,0]],v[t[:,2]]-v[t[:,0]]);n=np.zeros_like(v)
    for k in range(3):np.add.at(n,t[:,k],a)
    return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9)
