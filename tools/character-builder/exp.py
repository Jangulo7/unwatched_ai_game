import json,base64,numpy as np
def pack(parts,path,name,J=None,ret=False):
    blob=b'';hd=[]
    for p in parts:
        e={k:v for k,v in p.items() if not isinstance(v,np.ndarray)};e['a']={}
        for k,v in p.items():
            if isinstance(v,np.ndarray):
                s=1
                if k in('p','m0','m1','n1'):s=max(1e-6,float(np.abs(v).max()));v=np.round(v/s*32767).astype(np.int16)
                elif k in('nr','tg'):v=np.round(np.clip(v,-1,1)*127).astype(np.int8)
                elif k=='c':v=np.round(np.clip(v,0,1)**(1/2.2)*255).astype(np.uint8)
                elif k=='sw':v=np.round(v*255).astype(np.uint8)
                elif k=='uv':v=np.round(np.clip(v,0,1)*65535).astype(np.uint16)
                elif k=='i':v=v.astype(np.uint16 if v.max()<65536 else np.uint32)
                b=v.tobytes();e['a'][k]=[len(blob),int(v.size),{'int16':'i2','int8':'i1','uint8':'u1','uint16':'u2','uint32':'u4'}[str(v.dtype)],round(s,7)];blob+=b+b'\0'*((4-len(b)%4)%4)
        hd.append(e)
    t='CAST[%s]={h:%s,J:%s,b:"%s"};'%(json.dumps(name),json.dumps(hd,separators=(',',':')),json.dumps(J),base64.b64encode(blob).decode())
    if ret:return t
    open(path,'w').write('window.CAST=window.CAST||{};'+t);print(path,len(blob)//1024,'KB')
